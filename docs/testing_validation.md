# Testing and Validation

## Test Case 1: Data & AI Student Influenced Toward Cybersecurity
- **Input:** Courses: `Python Programming, Data Mining, Databases, Statistics`; Skills: `Python, SQL, pandas`; External advice: `Older friends told me to pick cybersecurity`.
- **Observed Output:** System ranked `Data Science and Applied AI` first, `Information Systems and Business Analytics` second, retrieved both sections from `career_tracks.md`, and explicitly noted that outside peer pressure was separated from skill alignment.

## Test Case 2: Backend-Oriented Student
- **Input:** Courses: `Object-Oriented Programming, Database Systems, Web Engineering`; Skills: `PHP, Laravel, SQL, REST APIs`.
- **Observed Output:** System ranked `Software and Backend Engineering` first with actionable starter steps.

## Current Limitations
1. Retrieval and keyword matching rely on lexical token overlap rather than dense vector embeddings.
2. Guidance is advisory and should be reviewed with a faculty academic advisor before final graduation-track selection.