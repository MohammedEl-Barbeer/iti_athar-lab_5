# Smart Career Path Advisor (RAG + Tool-Enabled AI Assistant)

## Overview
A web-based Generative AI career orientation assistant built for Computer Science and Information Systems students. It helps students evaluate computing career tracks based on their actual courses, skills, and interests rather than subjective peer pressure.

## Architecture
- **Frontend:** HTML5, CSS3, JavaScript (ES6), Bootstrap 5.3.8 (`index.php`, `assets/`).
- **Bridge API:** PHP (`api.php`) validating user input and invoking the Python engine via `proc_open`.
- **AI Engine:** Python (`python_engine/career_agent.py`) implementing local RAG retrieval (`retrieve_tracks_context`), track-fit evaluation (`evaluate_track_fit`), and OpenAI tool calling.

## Setup and Run
1. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
2. Install Python dependencies: `pip install -r requirements.txt`.
3. Place the folder inside your local Apache/XAMPP `htdocs` directory and open `http://localhost/athar-career-assistant/index.php`.

## Project Demo



https://github.com/user-attachments/assets/6cb65a38-7343-4f22-9839-2370ea3cd1bc






