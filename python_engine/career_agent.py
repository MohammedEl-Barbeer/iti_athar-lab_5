import json
import os
import re
import sys
from pathlib import Path
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
KB_PATH = BASE_DIR / "data" / "career_tracks.md"

TRACK_PROFILES = {
    "Software and Backend Engineering": {
        "keywords": {"api", "backend", "oop", "java", "php", "laravel", "sql", "database", "system", "code", "web", "architecture"},
        "next_steps": [
            "Build one complete REST API or backend service with database persistence.",
            "Strengthen data structures, SQL query optimization, and Git workflows.",
            "Review your project architecture with an academic advisor or backend engineer."
        ],
    },
    "Data Science and Applied AI": {
        "keywords": {"data", "ai", "ml", "python", "statistics", "model", "mining", "analysis", "analytics", "deep"},
        "next_steps": [
            "Complete an end-to-end data cleaning, modeling, and evaluation notebook.",
            "Deepen Python, probability/statistics, and SQL skills.",
            "Compare research-oriented vs. applied engineering roles before selecting a graduation project."
        ],
    },
    "Information Systems and Business Analytics": {
        "keywords": {"is", "information", "systems", "business", "decision", "sql", "analysis", "process", "report", "erp"},
        "next_steps": [
            "Model a real organizational workflow with clear entities, KPIs, and reporting needs.",
            "Practice SQL analytics and interactive dashboard design.",
            "Select elective courses focused on enterprise systems and decision support."
        ],
    },
    "Cybersecurity": {
        "keywords": {"security", "network", "networks", "linux", "os", "vulnerability", "defense", "access", "auth"},
        "next_steps": [
            "Master computer networking, operating systems, and authentication fundamentals.",
            "Practice secure configuration and vulnerability assessment in isolated labs.",
            "Evaluate entry-level roles realistically before chasing advanced certifications."
        ],
    },
}


def load_kb_chunks(path: Path) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    return [sec.strip() for sec in text.split("\n## ") if sec.strip()]


STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "your", "you",
    "are", "can", "into", "or", "of", "to", "in", "on", "a", "an", "is",
    "courses", "skills", "interests", "advice", "heard", "others", "none",
}


def retrieve_tracks_context(query: str, top_k: int = 2) -> list[str]:
    chunks = load_kb_chunks(KB_PATH)
    if not chunks:
        return ["Knowledge base file not found."]
    query_tokens = {
        t for t in re.findall(r"[a-zA-Z0-9_]+", query.lower())
        if len(t) > 2 and t not in STOPWORDS
    }
    if not query_tokens:
        return []
    scored = []
    for chunk in chunks:
        chunk_tokens = {
            t for t in re.findall(r"[a-zA-Z0-9_]+", chunk.lower())
            if len(t) > 2 and t not in STOPWORDS
        }
        scored.append((len(query_tokens & chunk_tokens), chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in scored[:top_k] if score > 0]

def evaluate_track_fit(courses: str, skills: str, interests: str, external_advice: str) -> dict:
    combined = f"{courses} {skills} {interests}".lower()
    tokens = set(re.findall(r"[a-zA-Z0-9_]+", combined))
    rankings = []
    for track_name, profile in TRACK_PROFILES.items():
        matched = sorted(tokens & profile["keywords"])
        rankings.append({
            "track": track_name,
            "match_score": len(matched),
            "matched_signals": matched,
            "starter_steps": profile["next_steps"],
        })
    rankings.sort(key=lambda x: x["match_score"], reverse=True)
    matched_rankings = [item for item in rankings if item["match_score"] > 0]
    has_strong_match = len(matched_rankings) > 0

    return {
        "has_strong_match": has_strong_match,
        "top_tracks": matched_rankings[:2],
        "peer_pressure_note": (
            "External opinions from older peers were treated as secondary context only; "
            "recommendations prioritize your own courses, skills, and interests."
            if external_advice.strip()
            else "Recommendations are grounded directly in your stated courses, skills, and interests."
        ),
    }


TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "retrieve_tracks_context",
            "description": "Retrieve relevant career track descriptions and required courses from the local knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "evaluate_track_fit",
            "description": "Evaluate fit between student courses, skills, and interests against computing career tracks.",
            "parameters": {
                "type": "object",
                "properties": {
                    "courses": {"type": "string"},
                    "skills": {"type": "string"},
                    "interests": {"type": "string"},
                    "external_advice": {"type": "string"},
                },
                "required": ["courses", "skills", "interests"],
            },
        },
    },
]


def run_agent(payload: dict) -> dict:
    courses = str(payload.get("courses", "")).strip()
    skills = str(payload.get("skills", "")).strip()
    interests = str(payload.get("interests", "")).strip()
    external_advice = str(payload.get("external_advice", "")).strip()

    user_summary = (
        f"Courses: {courses}\n"
        f"Skills: {skills}\n"
        f"Interests: {interests}\n"
        f"Advice heard from others: {external_advice or 'None'}"
    )

    retrieved = retrieve_tracks_context(user_summary)
    fit_data = evaluate_track_fit(courses, skills, interests, external_advice)

    api_key = os.getenv("AI_API_KEY", "").strip()
    model = os.getenv("AI_MODEL", "").strip()

    if not api_key:
        if not fit_data["has_strong_match"]:
            advice_text = (
                "No computing career tracks in the knowledge base matched your stated courses, skills, or interests.\n"
                "Please add computing courses, programming languages, or technical domains to evaluate track fit."
            )
        else:
            top = fit_data["top_tracks"][0]
            second_line = ""
            if len(fit_data["top_tracks"]) > 1:
                second = fit_data["top_tracks"][1]
                second_line = f"Alternative Track to Compare: {second['track']}.\n"
            advice_text = (
                f"Primary Suggested Track: {top['track']} (Matched signals: {', '.join(top['matched_signals'])}).\n"
                f"{second_line}"
                f"{fit_data['peer_pressure_note']}\n"
                "Discuss these options with your academic advisor before making a final commitment."
            )
        return {
            "mode": "local_fallback",
            "advice": advice_text,
            "has_strong_match": fit_data["has_strong_match"],
            "top_tracks": fit_data["top_tracks"],
            "retrieved_context": retrieved,
            "peer_pressure_note": fit_data["peer_pressure_note"],
        }

    messages = [
        {
            "role": "system",
            "content": (
                "You are an objective academic and career advisor for Computer Science and Information Systems students. "
                "Always call retrieve_tracks_context and evaluate_track_fit first. Ground recommendations strictly in "
                "the returned tracks and the student's actual courses, skills, and interests rather than subjective "
                "pressure from older peers. Never invent track names or courses not present in the tool outputs. "
                "If has_strong_match is false or top_tracks is empty, explicitly state that no computing track matched "
                "the current inputs and ask for computing courses or technical skills without recommending a specific track. "
                "Keep guidance concise, balanced, and actionable, and avoid em-dashes."
            ),
        },
        {"role": "user", "content": user_summary},
    ]

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    for _ in range(3):
        reasoning_effort = os.getenv("AI_REASONING_EFFORT", "").strip()
        if not reasoning_effort and "gpt-6" in model.lower():
            reasoning_effort = "none"

        request_payload = {
            "model": model,
            "messages": messages,
            "tools": TOOLS_SCHEMA,
            "tool_choice": "auto",
            "temperature": 0.1,
        }
        if reasoning_effort:
            request_payload["reasoning_effort"] = reasoning_effort

        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=request_payload,
            timeout=30,
        )

        if not resp.ok:
            raise RuntimeError(f"OpenAI HTTP {resp.status_code}: {resp.text}")

        msg = resp.json()["choices"][0]["message"]
        messages.append(msg)

        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            return {
                "mode": "llm_with_tools",
                "advice": msg.get("content", ""),
                "has_strong_match": fit_data["has_strong_match"],
                "top_tracks": fit_data["top_tracks"],
                "retrieved_context": retrieved,
                "peer_pressure_note": fit_data["peer_pressure_note"],
            }

        for tc in tool_calls:
            fn = tc["function"]["name"]
            args = json.loads(tc["function"].get("arguments") or "{}")
            if fn == "retrieve_tracks_context":
                tool_out = json.dumps(retrieve_tracks_context(args.get("query", user_summary)), ensure_ascii=False)
            elif fn == "evaluate_track_fit":
                tool_out = json.dumps(
                    evaluate_track_fit(
                        args.get("courses", courses),
                        args.get("skills", skills),
                        args.get("interests", interests),
                        args.get("external_advice", external_advice),
                    ),
                    ensure_ascii=False,
                )
            else:
                tool_out = json.dumps({"error": "Unknown tool"})
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": tool_out})

    return {
        "mode": "llm_timeout_fallback",
        "advice": "Could not complete tool loop in time; showing structured evaluation.",
        "has_strong_match": fit_data["has_strong_match"],
        "top_tracks": fit_data["top_tracks"],
        "retrieved_context": retrieved,
        "peer_pressure_note": fit_data["peer_pressure_note"],
    }


def main() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        raw_input = sys.stdin.read()
        payload = json.loads(raw_input) if raw_input.strip() else {}
        result = run_agent(payload)
        print(json.dumps({"ok": True, "data": result}, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))


if __name__ == "__main__":
    main()