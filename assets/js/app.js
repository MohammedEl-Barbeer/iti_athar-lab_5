document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("advisorForm");
    const sampleBtn = document.getElementById("sampleBtn");
    const clearBtn = document.getElementById("clearBtn");
    const copyBtn = document.getElementById("copyAdviceBtn");
    const submitBtn = document.getElementById("submitBtn");
    const alertBox = document.getElementById("alertBox");
    const loadingBox = document.getElementById("loadingBox");
    const resultContainer = document.getElementById("resultContainer");

    sampleBtn?.addEventListener("click", () => {
        document.getElementById("courses").value = "Python Programming, Data Mining, Databases, Statistics";
        document.getElementById("skills").value = "Python, SQL, data analysis, pandas";
        document.getElementById("interests").value = "Working with real datasets and building predictive models";
        document.getElementById("externalAdvice").value = "Older friends told me to pick cybersecurity because it sounds popular";
    });

    clearBtn?.addEventListener("click", () => {
        form.reset();
        alertBox.classList.add("d-none");
        resultContainer.classList.add("d-none");
    });

    copyBtn?.addEventListener("click", async () => {
        const adviceEl = document.getElementById("adviceOutput");
        const text = (adviceEl?.innerText || "").trim();
        if (!text) return;

        try {
            await navigator.clipboard.writeText(text);
            const originalText = copyBtn.textContent;
            copyBtn.textContent = "Copied";
            setTimeout(() => {
                copyBtn.textContent = originalText;
            }, 1500);
        } catch (_) {
            // تجاهل خطأ الحافظة بهدوء إذا لم يكن مدعوماً
        }
    });

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        alertBox.classList.add("d-none");
        resultContainer.classList.add("d-none");
        loadingBox.classList.remove("d-none");
        submitBtn.disabled = true;

        const payload = {
            courses: document.getElementById("courses").value,
            skills: document.getElementById("skills").value,
            interests: document.getElementById("interests").value,
            external_advice: document.getElementById("externalAdvice").value,
        };

        try {
            const response = await fetch("api.php", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(payload),
            });
            const json = await response.json();

            if (!response.ok || !json.ok) {
                const detailText = json.details ? ` (${json.details})` : "";
                throw new Error((json.error || "Unexpected server error.") + detailText);
            }

            renderResult(json.data);
        } catch (err) {
            alertBox.textContent = err.message;
            alertBox.classList.remove("d-none");
        } finally {
            loadingBox.classList.add("d-none");
            submitBtn.disabled = false;
        }
    });

    function formatInlineBold(text) {
        return escapeHtml(text).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    }

    function formatAdviceHtml(rawText) {
        const cleaned = String(rawText || "")
            .replaceAll("\uFFFD", "'")
            .replaceAll("\u2014", ", ");

        const blocks = cleaned
            .split(/\n\s*\n/)
            .map((b) => b.trim())
            .filter(Boolean);

        return blocks
            .map((block) => {
                const lines = block.split("\n").map((l) => l.trim()).filter(Boolean);
                const allBullets = lines.length > 0 && lines.every((l) => l.startsWith("- "));

                if (allBullets) {
                    const items = lines
                        .map((l) => `<li>${formatInlineBold(l.slice(2).trim())}</li>`)
                        .join("");
                    return `<ul>${items}</ul>`;
                }

                const htmlLines = lines.map((l) => {
                    if (l.startsWith("- ")) {
                        return `&bull; ${formatInlineBold(l.slice(2).trim())}`;
                    }
                    return formatInlineBold(l);
                });

                return `<p>${htmlLines.join("<br>")}</p>`;
            })
            .join("");
    }

    function renderResult(data) {
        const modeLabel = data.mode === "llm_with_tools" ? "LLM + RAG + Tools" : (data.mode || "");
        document.getElementById("modeBadge").textContent = modeLabel;

        const peerNoteEl = document.getElementById("peerNote");
        peerNoteEl.textContent = data.peer_pressure_note || "";
        peerNoteEl.classList.toggle("d-none", !data.peer_pressure_note);
        peerNoteEl.classList.add("peer-banner");

        document.getElementById("adviceOutput").innerHTML = formatAdviceHtml(data.advice);

        const tracksOutput = document.getElementById("tracksOutput");
        tracksOutput.innerHTML = "";
        const tracks = data.top_tracks || [];

        if (tracks.length === 0) {
            tracksOutput.innerHTML = `
    <div class="alert alert-light border text-secondary small mb-0 w-100">
      No computing career tracks matched your current profile inputs. Add computing courses, programming tools, or technical interests to see ranked tracks.
    </div>
  `;
        } else {
            tracks.forEach((item, idx) => {
                const col = document.createElement("div");
                col.className = "col-md-6";

                const signals = item.matched_signals || [];
                const badgesHtml = signals.length
                    ? signals.map((sig) => `<span class="signal-badge">${escapeHtml(sig)}</span>`).join("")
                    : `<span class="signal-badge">general profile</span>`;

                const stepsHtml = (item.starter_steps || [])
                    .map((s) => `<li>${escapeHtml(s)}</li>`)
                    .join("");

                const rankLabel = idx === 0 ? "Primary Match" : "Secondary Option";
                const matchCountText = `${signals.length} ${signals.length === 1 ? "signal" : "signals"}`;
                const primaryClass = idx === 0 ? "track-card-primary" : "";

                col.innerHTML = `
          <div class="track-card ${primaryClass}">
            <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
              <h6 class="fw-bold mb-0">${escapeHtml(item.track)}</h6>
              <span class="badge text-bg-light border text-dark text-nowrap">${rankLabel}</span>
            </div>
            <div class="small text-secondary mb-2">Matched: ${escapeHtml(matchCountText)}</div>
            <div class="mb-2">${badgesHtml}</div>
            <ul class="small mb-0 ps-3 text-secondary">${stepsHtml}</ul>
          </div>
        `;
                tracksOutput.appendChild(col);
            });
        }

        const ragOutput = document.getElementById("ragOutput");
        ragOutput.innerHTML = "";
        const chunks = data.retrieved_context || [];

        if (chunks.length === 0) {
            ragOutput.innerHTML = `<div class="text-secondary small">No matching knowledge base entries retrieved for this input.</div>`;
        } else {
            chunks.forEach((chunk) => {
                const div = document.createElement("div");
                div.className = "rag-snippet";
                div.textContent = String(chunk || "").replaceAll("\uFFFD", "'");
                ragOutput.appendChild(div);
            });
        }

        resultContainer.classList.remove("d-none");
    }

    function escapeHtml(str) {
        return String(str)
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")
            .replaceAll('"', "&quot;");
    }
});