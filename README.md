# AI Interview Bot — College Placement Interview System

A complete, working web application for an Arts and Science College placement interview workflow:

**Domain Selection → Resume Upload → AI Resume Screening → Round 1: Aptitude → Round 2: Coding → Round 3: AI HR Interview → Final Result**

No candidate registration is required (no name, email, phone, college, or department fields). Each candidate session is tracked anonymously via a generated Attempt ID stored in SQLite.

---

## Features Implemented

1. **Domain Selection & PDF Resume Upload**
   - 7 placement domains: Python Developer, Java Developer, Full Stack Developer, Web Developer, Data Science, Artificial Intelligence & Machine Learning, Software Testing.
   - Real PDF text extraction using **PyMuPDF (`fitz`)**.
   - Resume matching score based on extracted domain skills, education, projects, internship/work experience, certifications, and resume structure.
   - Screening feedback includes detected strengths, gaps, suggested technologies, project ideas, formatting tips, and domain-specific learning recommendations.
   - Every successfully screened, readable PDF unlocks Round 1 (Aptitude), regardless of the matching score.

2. **Round 1 – Aptitude Test**
   - 10 multiple-choice questions sampled across Quantitative Aptitude, Logical Reasoning, and Verbal Ability.
   - 15-minute live countdown timer synced with backend start timestamp.
   - Automatic grading and section-wise feedback. Passing score: **60%**.

3. **Round 2 – Coding Test**
   - 2 domain-specific coding problems (1 Easy, 1 Medium) per domain.
   - Code editor supporting Python, Java, and C language selection.
   - **Run Sample Tests** and **Submit Coding Round** (evaluates both sample and hidden test cases). Passing score: **60%**.
   - **Local Execution Limitations:** Avoids paid compiler APIs. Python executes locally in a temporary directory with AST import/builtin restrictions and a 3-second timeout. Java (`javac`/`java`) and C (`gcc`) run locally only if JDK / GCC are installed in the system `PATH`; otherwise the UI clearly reports the missing local compiler.

4. **Round 3 – AI HR Interview**
   - Interactive placement chatbot asking 5 questions one at a time based on the selected domain and previous candidate answers.
   - Evaluates each answer on **Relevance**, **Communication**, and **Clarity**, computes final HR score, and generates structured feedback.
   - Supports optional `OPENAI_API_KEY` or `GEMINI_API_KEY` via `.env`, with a built-in rule-based NLP evaluator and adaptive follow-up engine as a zero-crash fallback when no API key is configured.

5. **Anti-Cheating Monitoring**
   - Activates on Round 1 start and monitors Aptitude, Coding, and HR rounds.
   - Requests Fullscreen mode and detects tab switching, window visibility changes, window blur, and fullscreen exits.
   - Issues warnings on violations 1–2 and marks the attempt as `TERMINATED` at 3 violations or upon explicit exam exit / page unload (`navigator.sendBeacon`).
   - Terminated attempts cannot be restarted without Admin authorization (`Authorize Resume` in Admin Dashboard).
   - *Browser Limitation Note:* Standard web browsers do not allow JavaScript to permanently prevent a user from force-closing a window or tab; `beforeunload` confirmation and `pagehide` beacon reporting are used to record termination when a candidate leaves.

6. **Final Result & Admin Dashboard**
   - Final Result page displays selected domain, all 4 round scores, overall weighted score, Pass/Fail/Terminated status, and round-by-round feedback.
   - Admin Dashboard provides summary KPIs, attempt details, violation logs, `Authorize Resume` for terminated attempts, and CSV / JSON export.

---

## Project Structure

```text
AI-Interview Bot/
├── backend/
│   ├── main.py                  # FastAPI routes & exam workflow state machine
│   ├── database.py              # SQLite schema & connection helpers
│   ├── domains.py               # 7 placement domains & skill sets
│   ├── requirements.txt
│   └── services/
│       ├── resume_screener.py   # PyMuPDF text extraction & scoring rubric
│       ├── aptitude_bank.py     # Quant, Logical, Verbal MCQ bank & evaluator
│       ├── coding_engine.py     # Domain coding problems & local sandbox runner
│       └── hr_interviewer.py    # Adaptive 5-question AI HR engine + LLM fallback
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── api.js
│       └── components/
│           ├── Navbar.jsx
│           ├── ProgressTracker.jsx
│           ├── ExamMonitor.jsx
│           ├── DomainResumeStage.jsx
│           ├── AptitudeStage.jsx
│           ├── CodingStage.jsx
│           ├── HrInterviewStage.jsx
│           ├── FinalResultStage.jsx
│           └── AdminDashboard.jsx
├── .env.example
├── requirements.txt
└── README.md
```

---

## Setup & Running Locally

### 1. Backend (FastAPI + SQLite)
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Install dependencies:
pip install -r requirements.txt
# Optional: copy ..\.env.example to .env and add OPENAI_API_KEY or GEMINI_API_KEY
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend (React + Vite + Tailwind CSS)
```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` in your browser.
