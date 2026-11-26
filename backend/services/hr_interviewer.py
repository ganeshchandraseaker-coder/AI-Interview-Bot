import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from domains import DOMAIN_MAP

TOTAL_HR_QUESTIONS = 5

DOMAIN_HR_FOCUS = {
    "Python Developer": ["FastAPI", "Django", "OOP", "SQL", "debugging", "REST APIs", "testing"],
    "Java Developer": ["Java", "Spring Boot", "OOP", "collections", "SQL", "exception handling", "multithreading"],
    "Full Stack Developer": ["React", "API", "database", "frontend", "backend", "authentication", "deployment"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "responsive", "accessibility", "React", "browser"],
    "Data Science": ["data", "pandas", "statistics", "visualization", "SQL", "EDA", "insights"],
    "Artificial Intelligence & Machine Learning": ["model", "training", "overfitting", "features", "accuracy", "neural", "dataset"],
    "Software Testing": ["test cases", "bugs", "regression", "automation", "Selenium", "API testing", "quality"],
}

TECH_TERMS_FOR_FOLLOWUP = [
    "python", "java", "react", "fastapi", "django", "flask", "spring", "sql", "sqlite",
    "mysql", "mongodb", "pandas", "numpy", "machine learning", "deep learning", "selenium",
    "postman", "api", "rest", "html", "css", "javascript", "docker", "git", "testing",
    "automation", "dashboard", "chatbot", "prediction", "classification", "database",
]


def build_initial_hr_greeting(domain: str) -> list[dict[str, str]]:
    greeting = (
        f"Welcome to the AI HR Interview round for the {domain} placement track. "
        f"I will ask you {TOTAL_HR_QUESTIONS} questions one at a time, adapting to your domain and your responses. "
        "Please answer clearly and concisely with concrete examples from your coursework or projects."
    )
    q1 = (
        f"Question 1 of {TOTAL_HR_QUESTIONS}: Why are you interested in a {domain} role, "
        "and which academic or personal project best prepared you for it?"
    )
    return [
        {"role": "assistant", "content": greeting, "kind": "greeting"},
        {"role": "assistant", "content": q1, "kind": "question", "question_number": 1},
    ]


def _extract_key_topic(answer: str) -> str | None:
    lower = answer.lower()
    for term in TECH_TERMS_FOR_FOLLOWUP:
        if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", lower):
            return term
    # Otherwise pick a meaningful noun-like word (>= 5 chars)
    stopwords = {
        "about", "which", "their", "there", "where", "would", "could", "should",
        "because", "project", "worked", "using", "learned", "through", "really",
        "always", "think", "myself", "college", "degree", "interview", "experience",
    }
    words = [w for w in re.findall(r"[a-zA-Z]{5,}", lower) if w not in stopwords]
    return words[0] if words else None


def _rule_based_evaluate_answer(question_text: str, answer_text: str, domain: str, q_num: int) -> dict[str, Any]:
    text = answer_text.strip()
    lower = text.lower()
    words = re.findall(r"[a-zA-Z0-9\+\.#]+", text)
    word_count = len(words)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]

    # Relevance (0 - 100): domain alignment + concrete examples/action words
    domain_terms = [t.lower() for t in DOMAIN_HR_FOCUS.get(domain, [])] + [
        t.lower() for t in DOMAIN_MAP[domain]["core_skills"][:10]
    ]
    matched_domain = sum(1 for term in set(domain_terms) if term in lower)
    example_signals = sum(
        1 for kw in ["project", "built", "developed", "solved", "team", "learned", "tested", "designed", "improved", "challenge", "result", "because", "example"]
        if kw in lower
    )
    if word_count < 5:
        relevance = 25.0
    else:
        relevance = min(100.0, 42.0 + matched_domain * 11.0 + example_signals * 8.0)

    # Communication (0 - 100): adequate depth, sentence flow, professional tone
    filler_count = sum(lower.count(f) for f in ["idk", "dont know", "don't know", "nothing", "whatever", "no idea"])
    if word_count < 6:
        communication = 25.0
    elif word_count < 15:
        communication = 55.0
    elif word_count <= 95:
        communication = 78.0 + min(len(sentences) * 4.0, 16.0)
    else:
        communication = 88.0
    communication = max(20.0, min(100.0, communication - filler_count * 20.0))

    # Clarity (0 - 100): lexical variety, structured expression, punctuation/sentences
    unique_ratio = len(set(w.lower() for w in words)) / max(word_count, 1)
    has_structure = len(sentences) >= 2 or ("," in text and word_count >= 15)
    clarity = 45.0 + (22.0 if has_structure else 6.0) + min(unique_ratio * 35.0, 28.0)
    if word_count < 8:
        clarity = min(clarity, 42.0)
    clarity = round(max(20.0, min(100.0, clarity - filler_count * 15.0)), 1)

    relevance = round(relevance, 1)
    communication = round(communication, 1)
    overall = round((relevance * 0.4 + communication * 0.3 + clarity * 0.3), 1)

    notes = []
    if word_count < 15:
        notes.append("Response was brief; adding concrete project details would strengthen impact.")
    else:
        notes.append("Good level of detail in your explanation.")
    if matched_domain > 0:
        notes.append(f"Connected answer well to {domain} concepts.")
    else:
        notes.append(f"Try tying answers more explicitly to {domain} tools or practices.")

    return {
        "question_number": q_num,
        "question": question_text,
        "answer": text,
        "relevance": relevance,
        "communication": communication,
        "clarity": clarity,
        "overall": overall,
        "feedback": " ".join(notes),
        "mode": "rule_based",
    }


def _rule_based_next_question(domain: str, next_q_num: int, last_answer: str) -> str:
    topic = _extract_key_topic(last_answer)
    topic_ref = f"You mentioned {topic} earlier — " if topic else ""

    if next_q_num == 2:
        return (
            f"Question 2 of {TOTAL_HR_QUESTIONS}: {topic_ref}"
            f"tell me about a challenging bug or technical obstacle you encountered while working in {domain}. "
            "How did you diagnose and resolve it?"
        )
    if next_q_num == 3:
        return (
            f"Question 3 of {TOTAL_HR_QUESTIONS}: "
            "Describe a situation where you had to collaborate in a team or meet a tight academic deadline. "
            "How did you communicate progress and handle disagreements or blockers?"
        )
    if next_q_num == 4:
        return (
            f"Question 4 of {TOTAL_HR_QUESTIONS}: {topic_ref}"
            f"technology evolves quickly in {domain}. What new skill or concept did you learn recently outside your syllabus, "
            "and how did you practice it?"
        )
    return (
        f"Question 5 of {TOTAL_HR_QUESTIONS}: "
        f"If you are selected for this {domain} placement role, what are your career goals for the first year, "
        "and why should the placement panel recommend you?"
    )


def _try_llm_evaluate_and_next(
    domain: str,
    history: list[dict[str, Any]],
    last_question: str,
    last_answer: str,
    next_q_num: int | None,
) -> tuple[dict[str, Any], str | None] | None:
    """Optional LLM integration if OPENAI_API_KEY or GEMINI_API_KEY is configured in env."""
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not openai_key and not gemini_key:
        return None

    system_prompt = (
        f"You are an Arts and Science College placement HR interviewer for the '{domain}' role. "
        "Evaluate the candidate's latest answer on Relevance (0-100), Communication (0-100), and Clarity (0-100), "
        "give 1-2 sentences of constructive feedback, and if next_q_num is provided, generate a contextual next HR question "
        "(referencing their previous answer). Respond strictly as JSON with keys: "
        "relevance, communication, clarity, feedback, next_question (string or null)."
    )
    user_payload = json.dumps({
        "domain": domain,
        "last_question": last_question,
        "last_answer": last_answer,
        "next_q_num": next_q_num,
        "total_questions": TOTAL_HR_QUESTIONS,
        "recent_history": history[-4:],
    })

    try:
        if openai_key:
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=json.dumps({
                    "model": model,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_payload},
                    ],
                    "temperature": 0.4,
                }).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {openai_key}",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                parsed = json.loads(body["choices"][0]["message"]["content"])
        else:
            model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
            req = urllib.request.Request(
                url,
                data=json.dumps({
                    "contents": [{"parts": [{"text": f"{system_prompt}\n\nInput:\n{user_payload}"}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(raw_text)

        rel = round(float(parsed["relevance"]), 1)
        comm = round(float(parsed["communication"]), 1)
        clar = round(float(parsed["clarity"]), 1)
        eval_obj = {
            "relevance": rel,
            "communication": comm,
            "clarity": clar,
            "overall": round(rel * 0.4 + comm * 0.3 + clar * 0.3, 1),
            "feedback": str(parsed.get("feedback", "")).strip(),
            "mode": "llm_api",
        }
        next_q = parsed.get("next_question")
        if next_q_num and next_q:
            next_q = f"Question {next_q_num} of {TOTAL_HR_QUESTIONS}: {next_q}"
        else:
            next_q = None
        return eval_obj, next_q
    except (urllib.error.URLError, KeyError, ValueError, json.JSONDecodeError, TimeoutError):
        return None


def process_hr_turn(
    domain: str,
    messages: list[dict[str, Any]],
    evaluations: list[dict[str, Any]],
    candidate_answer: str,
) -> dict[str, Any]:
    answered_count = len(evaluations)
    current_q_num = answered_count + 1
    question_msgs = [m for m in messages if m.get("kind") == "question"]
    last_question = question_msgs[-1]["content"] if question_msgs else f"Question {current_q_num}"

    next_q_num = current_q_num + 1 if current_q_num < TOTAL_HR_QUESTIONS else None

    llm_result = _try_llm_evaluate_and_next(domain, messages, last_question, candidate_answer, next_q_num)
    if llm_result:
        eval_data, next_question = llm_result
        eval_data["question_number"] = current_q_num
        eval_data["question"] = last_question
        eval_data["answer"] = candidate_answer.strip()
        if next_q_num and not next_question:
            next_question = _rule_based_next_question(domain, next_q_num, candidate_answer)
    else:
        eval_data = _rule_based_evaluate_answer(last_question, candidate_answer, domain, current_q_num)
        next_question = _rule_based_next_question(domain, next_q_num, candidate_answer) if next_q_num else None

    updated_messages = list(messages)
    updated_messages.append({"role": "user", "content": candidate_answer.strip(), "kind": "answer", "question_number": current_q_num})
    updated_evaluations = list(evaluations) + [eval_data]

    completed = len(updated_evaluations) >= TOTAL_HR_QUESTIONS
    summary_payload = None

    if not completed and next_question:
        updated_messages.append({
            "role": "assistant",
            "content": next_question,
            "kind": "question",
            "question_number": next_q_num,
        })
    else:
        avg_rel = round(sum(e["relevance"] for e in updated_evaluations) / TOTAL_HR_QUESTIONS, 1)
        avg_comm = round(sum(e["communication"] for e in updated_evaluations) / TOTAL_HR_QUESTIONS, 1)
        avg_clar = round(sum(e["clarity"] for e in updated_evaluations) / TOTAL_HR_QUESTIONS, 1)
        final_hr_score = round(sum(e["overall"] for e in updated_evaluations) / TOTAL_HR_QUESTIONS, 1)
        passed = final_hr_score >= 60.0

        strengths = []
        improvements = []
        if avg_rel >= 70:
            strengths.append("strong role alignment and relevant examples")
        else:
            improvements.append(f"incorporate more {domain}-specific project examples")
        if avg_comm >= 70:
            strengths.append("clear and confident communication")
        else:
            improvements.append("elaborate answers with structured reasoning")
        if avg_clar >= 70:
            strengths.append("well-organized responses")
        else:
            improvements.append("avoid overly brief one-line replies and structure thoughts into 2-3 clear sentences")

        feedback_text = (
            f"HR Interview Completed. Score: {final_hr_score}/100 "
            f"(Relevance: {avg_rel}%, Communication: {avg_comm}%, Clarity: {avg_clar}%). "
            + (f"Strengths: {', '.join(strengths)}. " if strengths else "")
            + (f"Suggestions: {', '.join(improvements)}." if improvements else "Well-rounded HR performance.")
        )

        updated_messages.append({
            "role": "assistant",
            "content": "Thank you for completing all 5 HR interview questions. Your evaluation is now ready.",
            "kind": "closing",
        })
        summary_payload = {
            "score": final_hr_score,
            "passed": passed,
            "threshold": 60,
            "dimensions": {
                "relevance": avg_rel,
                "communication": avg_comm,
                "clarity": avg_clar,
            },
            "feedback": feedback_text,
            "evaluation_mode": eval_data.get("mode", "rule_based"),
            "per_question": updated_evaluations,
        }

    return {
        "messages": updated_messages,
        "evaluations": updated_evaluations,
        "latest_evaluation": eval_data,
        "completed": completed,
        "summary": summary_payload,
    }
