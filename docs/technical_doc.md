# Technical Documentation

## Purpose
Undergraduate computing students often struggle to select a career specialization and frequently follow subjective advice from older peers rather than their own strengths. This application provides structured, evidence-grounded career orientation.

## Selected LLM and Architecture
- **LLM:** OpenAI Chat Completions (`gpt-6-luna`, configurable in `.env`) with function/tool calling.
- **Hybrid Design (RAG + Tools):**
    1. `retrieve_tracks_context`: Retrieves relevant track definitions and prerequisite courses from `data/career_tracks.md`.
    2. `evaluate_track_fit`: Scores alignment against student courses, skills, and interests, separating objective fit from outside peer pressure.
- **Web Stack:** Bootstrap 5.3.8 + JavaScript frontend communicating asynchronously with `api.php`, which executes `python_engine/career_agent.py`.