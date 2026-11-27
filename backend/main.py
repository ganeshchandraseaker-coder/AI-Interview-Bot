import csv
import io
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from database import db_session, deserialize_json, init_db, serialize_json, utc_now_iso
from domains import DOMAIN_MAP, DOMAINS
from services.aptitude_bank import (
    evaluate_aptitude,
    generate_aptitude_questions,
    sanitize_questions_for_client,
)
from services.coding_engine import (
    evaluate_code_for_question,
    get_coding_questions_for_domain,
    get_runtime_capabilities,
    sanitize_coding_questions_for_client,
)
from services.hr_interviewer import TOTAL_HR_QUESTIONS, build_initial_hr_greeting, process_hr_turn
from services.resume_screener import analyze_resume, extract_text_from_pdf

load_dotenv()
init_db()

app = FastAPI(title="AI Interview Bot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

APTITUDE_DURATION_SECONDS = 15 * 60


class AptitudeSubmitRequest(BaseModel):
    answers: dict[str, int | None]


class CodingRunRequest(BaseModel):
    question_id: str
    language: str
    code: str


class CodingQuestionSubmission(BaseModel):
    question_id: str
    language: str
    code: str


class CodingSubmitRequest(BaseModel):
    submissions: list[CodingQuestionSubmission]


class HrAnswerRequest(BaseModel):
    answer: str


class ViolationRequest(BaseModel):
    violation_type: str
    stage: str
    details: str = ""


def _get_attempt_or_404(conn, attempt_id: str):
    row = conn.execute("SELECT * FROM attempts WHERE id = ?", (attempt_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Attempt not found.")
    return row


def _ensure_not_terminated(row) -> None:
    if row["status"] == "TERMINATED":
        raise HTTPException(
            status_code=403,
            detail="This attempt was TERMINATED due to exam monitoring rules or exit. Admin authorization is required to resume.",
        )


def _compute_overall_score(row_dict: dict[str, Any]) -> float:
    """Compute overall score across available scored rounds (Resume 15%, Aptitude 25%, Coding 35%, HR 25%)."""
    weights = [
        (row_dict.get("resume_score"), 0.15),
        (row_dict.get("aptitude_score"), 0.25),
        (row_dict.get("coding_score"), 0.35),
        (row_dict.get("hr_score"), 0.25),
    ]
    total_w = sum(w for val, w in weights if val is not None)
    if total_w == 0:
        return 0.0
    weighted = sum(float(val) * w for val, w in weights if val is not None)
    return round(weighted / total_w, 1)


def _format_attempt_for_client(conn, row) -> dict[str, Any]:
    d = dict(row)
    violations = [
        dict(v)
        for v in conn.execute(
            "SELECT violation_type, stage, details, created_at FROM violations WHERE attempt_id = ? ORDER BY id DESC",
            (d["id"],),
        ).fetchall()
    ]
    aptitude_questions = deserialize_json(d.get("aptitude_questions_json"))
    coding_questions = deserialize_json(d.get("coding_questions_json"))

    remaining_seconds = APTITUDE_DURATION_SECONDS
    if d.get("aptitude_started_at") and d.get("current_stage") == "APTITUDE":
        started = datetime.fromisoformat(d["aptitude_started_at"])
        elapsed = (datetime.now(timezone.utc) - started).total_seconds()
        remaining_seconds = max(0, int(APTITUDE_DURATION_SECONDS - elapsed))

    return {
        "id": d["id"],
        "domain": d["domain"],
        "resume_filename": d["resume_filename"],
        "resume_score": d["resume_score"],
        "resume_eligible": bool(d["resume_eligible"]),
        "resume_feedback": deserialize_json(d.get("resume_feedback_json")),
        "aptitude_started_at": d.get("aptitude_started_at"),
        "aptitude_remaining_seconds": remaining_seconds,
        "aptitude_questions": sanitize_questions_for_client(aptitude_questions) if aptitude_questions else None,
        "aptitude_score": d["aptitude_score"],
        "aptitude_passed": None if d["aptitude_passed"] is None else bool(d["aptitude_passed"]),
        "aptitude_feedback": deserialize_json(d.get("aptitude_feedback_json")),
        "coding_questions": sanitize_coding_questions_for_client(coding_questions) if coding_questions else None,
        "coding_capabilities": get_runtime_capabilities() if d["current_stage"] in ("CODING", "CODING_READY") else None,
        "coding_score": d["coding_score"],
        "coding_passed": None if d["coding_passed"] is None else bool(d["coding_passed"]),
        "coding_feedback": deserialize_json(d.get("coding_feedback_json")),
        "hr_messages": deserialize_json(d.get("hr_messages_json"), []),
        "hr_evaluations": deserialize_json(d.get("hr_evaluations_json"), []),
        "hr_score": d["hr_score"],
        "hr_passed": None if d["hr_passed"] is None else bool(d["hr_passed"]),
        "hr_feedback": deserialize_json(d.get("hr_feedback_json")),
        "current_stage": d["current_stage"],
        "status": d["status"],
        "final_result": d["final_result"],
        "overall_score": d["overall_score"],
        "termination_reason": d["termination_reason"],
        "violation_count": d["violation_count"],
        "admin_authorized_resume": bool(d["admin_authorized_resume"]),
        "violations": violations,
        "created_at": d["created_at"],
        "updated_at": d["updated_at"],
    }


@app.get("/api/health")
def health_check():
    return {"status": "ok", "coding_capabilities": get_runtime_capabilities()}


@app.get("/api/domains")
def list_domains():
    return {
        "domains": [
            {
                "id": d["id"],
                "name": d["name"],
                "tagline": d["tagline"],
                "sample_skills": d["core_skills"][:6],
            }
            for d in DOMAINS
        ]
    }


@app.post("/api/attempts/screen-resume")
async def screen_resume(domain: str = Form(...), file: UploadFile = File(...)):
    if domain not in DOMAIN_MAP:
        raise HTTPException(status_code=400, detail="Invalid domain selected.")
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a valid PDF resume (.pdf).")

    pdf_bytes = await file.read()
    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded PDF file is empty.")
    if len(pdf_bytes) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="PDF file size must be 8 MB or smaller.")

    try:
        resume_text, page_count = extract_text_from_pdf(pdf_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF. Please upload a valid, unencrypted, text-based PDF resume.",
        ) from exc

    if len(resume_text.strip()) < 20:
        raise HTTPException(
            status_code=400,
            detail="Could not extract readable text from the PDF. Please upload a text-based PDF resume (not a scanned image).",
        )

    analysis = analyze_resume(resume_text, domain, page_count)
    attempt_id = f"ATT-{uuid.uuid4().hex[:8].upper()}"
    now = utc_now_iso()
    current_stage = "APTITUDE_READY"
    status = "IN_PROGRESS"

    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO attempts (
                id, domain, resume_filename, resume_text, resume_score, resume_eligible,
                resume_feedback_json, current_stage, status, final_result, overall_score,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                attempt_id,
                domain,
                file.filename,
                resume_text[:20000],
                analysis["score"],
                1,
                serialize_json(analysis),
                current_stage,
                status,
                None,
                None,
                now,
                now,
            ),
        )
        row = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, row)


@app.get("/api/attempts/{attempt_id}")
def get_attempt(attempt_id: str):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, row)


@app.post("/api/attempts/{attempt_id}/aptitude/start")
def start_aptitude(attempt_id: str):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if not row["resume_text"] or not row["resume_feedback_json"]:
            raise HTTPException(
                status_code=400,
                detail="Please upload and screen a readable PDF resume before starting the Aptitude Test.",
            )
        if row["aptitude_submitted_at"]:
            raise HTTPException(status_code=400, detail="Aptitude Round has already been submitted.")

        questions = deserialize_json(row["aptitude_questions_json"])
        started_at = row["aptitude_started_at"]
        if not questions:
            questions = generate_aptitude_questions()
            started_at = utc_now_iso()
            conn.execute(
                """
                UPDATE attempts
                SET aptitude_questions_json = ?, aptitude_started_at = ?, current_stage = 'APTITUDE',
                    status = 'IN_PROGRESS', final_result = NULL, overall_score = NULL,
                    resume_eligible = 1, updated_at = ?
                WHERE id = ?
                """,
                (serialize_json(questions), started_at, utc_now_iso(), attempt_id),
            )
        elif row["current_stage"] != "APTITUDE":
            conn.execute(
                """
                UPDATE attempts
                SET current_stage = 'APTITUDE', status = 'IN_PROGRESS', final_result = NULL,
                    overall_score = NULL, resume_eligible = 1, updated_at = ?
                WHERE id = ?
                """,
                (utc_now_iso(), attempt_id),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/aptitude/submit")
def submit_aptitude(attempt_id: str, payload: AptitudeSubmitRequest):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if row["aptitude_submitted_at"]:
            raise HTTPException(status_code=400, detail="Aptitude test already submitted.")

        questions = deserialize_json(row["aptitude_questions_json"])
        if not questions:
            raise HTTPException(status_code=400, detail="Aptitude test has not been started.")

        evaluation = evaluate_aptitude(questions, payload.answers)
        now = utc_now_iso()
        passed = evaluation["passed"]
        next_stage = "CODING_READY" if passed else "FINAL_RESULT"
        next_status = "IN_PROGRESS" if passed else "TERMINATED"
        final_result = None if passed else "FAIL"

        row_dict = dict(row)
        row_dict["aptitude_score"] = evaluation["score"]
        overall = None if passed else _compute_overall_score(row_dict)
        termination_reason = (
            None
            if passed
            else f"Failed Round 1 (Aptitude) with a score of {evaluation['score']}%; passing score is 60%."
        )

        conn.execute(
            """
            UPDATE attempts
            SET aptitude_answers_json = ?, aptitude_submitted_at = ?, aptitude_score = ?,
                aptitude_passed = ?, aptitude_feedback_json = ?, current_stage = ?,
                status = ?, final_result = ?, overall_score = ?, termination_reason = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                serialize_json(payload.answers),
                now,
                evaluation["score"],
                1 if passed else 0,
                serialize_json(evaluation),
                next_stage,
                next_status,
                final_result,
                overall,
                termination_reason,
                now,
                attempt_id,
            ),
        )
        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/coding/start")
def start_coding(attempt_id: str):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if not row["aptitude_passed"]:
            raise HTTPException(status_code=403, detail="Pass the Aptitude Round (60%+) to unlock the Coding Round.")
        if row["coding_score"] is not None:
            raise HTTPException(status_code=400, detail="Coding Round has already been submitted.")

        questions = deserialize_json(row["coding_questions_json"])
        if not questions:
            questions = get_coding_questions_for_domain(row["domain"])
            conn.execute(
                """
                UPDATE attempts
                SET coding_questions_json = ?, current_stage = 'CODING', updated_at = ?
                WHERE id = ?
                """,
                (serialize_json(questions), utc_now_iso(), attempt_id),
            )
        elif row["current_stage"] != "CODING":
            conn.execute(
                "UPDATE attempts SET current_stage = 'CODING', updated_at = ? WHERE id = ?",
                (utc_now_iso(), attempt_id),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        data = _format_attempt_for_client(conn, updated)
        data["coding_capabilities"] = get_runtime_capabilities()
        return data


@app.post("/api/attempts/{attempt_id}/coding/run")
def run_coding_sample(attempt_id: str, payload: CodingRunRequest):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        questions = deserialize_json(row["coding_questions_json"]) or get_coding_questions_for_domain(row["domain"])
        target = next((q for q in questions if q["id"] == payload.question_id), None)
        if not target:
            raise HTTPException(status_code=404, detail="Coding question not found.")
        return evaluate_code_for_question(target, payload.language, payload.code, sample_only=True)


@app.post("/api/attempts/{attempt_id}/coding/submit")
def submit_coding(attempt_id: str, payload: CodingSubmitRequest):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if not row["aptitude_passed"]:
            raise HTTPException(status_code=403, detail="Aptitude Round must be passed first.")
        if row["coding_score"] is not None:
            raise HTTPException(status_code=400, detail="Coding Round has already been submitted.")

        questions = deserialize_json(row["coding_questions_json"]) or get_coding_questions_for_domain(row["domain"])
        sub_map = {s.question_id: s for s in payload.submissions}

        question_results = []
        total_passed = 0
        total_cases = 0

        for q in questions:
            sub = sub_map.get(q["id"])
            if sub and sub.code.strip():
                eval_res = evaluate_code_for_question(q, sub.language, sub.code, sample_only=False)
                lang_used = sub.language
            else:
                case_count = len(q["test_cases"])
                eval_res = {
                    "language": sub.language if sub else "python",
                    "compiler_unavailable": False,
                    "compile_error": "No solution submitted.",
                    "results": [],
                    "passed_count": 0,
                    "total_count": case_count,
                    "score": 0.0,
                }
                lang_used = eval_res["language"]

            total_passed += eval_res["passed_count"]
            total_cases += eval_res["total_count"]
            question_results.append({
                "question_id": q["id"],
                "title": q["title"],
                "difficulty": q["difficulty"],
                "language": lang_used,
                "passed_count": eval_res["passed_count"],
                "total_count": eval_res["total_count"],
                "score": eval_res["score"],
                "compile_error": eval_res.get("compile_error"),
                "compiler_unavailable": eval_res.get("compiler_unavailable", False),
                "results": eval_res["results"],
            })

        overall_coding_score = round((total_passed / total_cases) * 100.0, 1) if total_cases > 0 else 0.0
        passed = overall_coding_score >= 60.0
        now = utc_now_iso()

        feedback = {
            "score": overall_coding_score,
            "passed_cases": total_passed,
            "total_cases": total_cases,
            "passed": passed,
            "threshold": 60,
            "question_results": question_results,
            "summary": (
                f"Passed Coding Round with {total_passed}/{total_cases} test cases ({overall_coding_score}%)."
                if passed
                else f"Scored {total_passed}/{total_cases} test cases ({overall_coding_score}%), below the 60% cutoff."
            ),
        }

        next_stage = "HR_READY" if passed else "FINAL_RESULT"
        next_status = "IN_PROGRESS" if passed else "TERMINATED"
        final_result = None if passed else "FAIL"

        row_dict = dict(row)
        row_dict["coding_score"] = overall_coding_score
        overall = None if passed else _compute_overall_score(row_dict)
        termination_reason = (
            None
            if passed
            else f"Failed Round 2 (Coding) with a score of {overall_coding_score}%; passing score is 60%."
        )

        conn.execute(
            """
            UPDATE attempts
            SET coding_submissions_json = ?, coding_score = ?, coding_passed = ?,
                coding_feedback_json = ?, current_stage = ?, status = ?,
                final_result = ?, overall_score = ?, termination_reason = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                serialize_json([s.model_dump() for s in payload.submissions]),
                overall_coding_score,
                1 if passed else 0,
                serialize_json(feedback),
                next_stage,
                next_status,
                final_result,
                overall,
                termination_reason,
                now,
                attempt_id,
            ),
        )
        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/hr/start")
def start_hr(attempt_id: str):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if not row["coding_passed"]:
            raise HTTPException(status_code=403, detail="Pass the Coding Round (60%+) to unlock the AI HR Interview.")

        messages = deserialize_json(row["hr_messages_json"])
        if not messages:
            messages = build_initial_hr_greeting(row["domain"])
            conn.execute(
                """
                UPDATE attempts
                SET hr_messages_json = ?, hr_evaluations_json = ?, current_stage = 'HR', updated_at = ?
                WHERE id = ?
                """,
                (serialize_json(messages), serialize_json([]), utc_now_iso(), attempt_id),
            )
        elif row["current_stage"] not in ("HR", "FINAL_RESULT"):
            conn.execute(
                "UPDATE attempts SET current_stage = 'HR', updated_at = ? WHERE id = ?",
                (utc_now_iso(), attempt_id),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/hr/answer")
def submit_hr_answer(attempt_id: str, payload: HrAnswerRequest):
    answer_text = payload.answer.strip()
    if not answer_text:
        raise HTTPException(status_code=400, detail="Please enter an answer before submitting.")

    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        _ensure_not_terminated(row)
        if not row["coding_passed"]:
            raise HTTPException(status_code=403, detail="Coding Round must be passed first.")
        if row["hr_score"] is not None:
            raise HTTPException(status_code=400, detail="HR Interview has already been completed.")

        messages = deserialize_json(row["hr_messages_json"], [])
        evaluations = deserialize_json(row["hr_evaluations_json"], [])
        if len(evaluations) >= TOTAL_HR_QUESTIONS:
            raise HTTPException(status_code=400, detail="All 5 HR questions are already answered.")

        turn_res = process_hr_turn(row["domain"], messages, evaluations, answer_text)
        now = utc_now_iso()

        if turn_res["completed"] and turn_res["summary"]:
            summary = turn_res["summary"]
            hr_score = summary["score"]
            hr_passed = summary["passed"]
            row_dict = dict(row)
            row_dict["hr_score"] = hr_score
            overall_score = _compute_overall_score(row_dict)
            final_result = "PASS" if hr_passed else "FAIL"

            conn.execute(
                """
                UPDATE attempts
                SET hr_messages_json = ?, hr_evaluations_json = ?, hr_score = ?,
                    hr_passed = ?, hr_feedback_json = ?, current_stage = 'FINAL_RESULT',
                    status = 'COMPLETED', final_result = ?, overall_score = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    serialize_json(turn_res["messages"]),
                    serialize_json(turn_res["evaluations"]),
                    hr_score,
                    1 if hr_passed else 0,
                    serialize_json(summary),
                    final_result,
                    overall_score,
                    now,
                    attempt_id,
                ),
            )
        else:
            conn.execute(
                """
                UPDATE attempts
                SET hr_messages_json = ?, hr_evaluations_json = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    serialize_json(turn_res["messages"]),
                    serialize_json(turn_res["evaluations"]),
                    now,
                    attempt_id,
                ),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/violation")
def log_violation(attempt_id: str, payload: ViolationRequest):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        if row["status"] in ("COMPLETED", "TERMINATED"):
            return _format_attempt_for_client(conn, row)

        now = utc_now_iso()
        conn.execute(
            """
            INSERT INTO violations (attempt_id, violation_type, stage, details, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (attempt_id, payload.violation_type, payload.stage, payload.details, now),
        )
        new_count = int(row["violation_count"]) + 1
        max_violations = 3
        if new_count >= max_violations:
            reason = f"Exceeded maximum exam violations ({new_count}/{max_violations}: {payload.violation_type})."
            conn.execute(
                """
                UPDATE attempts
                SET violation_count = ?, status = 'TERMINATED', final_result = 'TERMINATED',
                    termination_reason = ?, overall_score = ?, updated_at = ?
                WHERE id = ?
                """,
                (new_count, reason, _compute_overall_score(dict(row)), now, attempt_id),
            )
        else:
            conn.execute(
                "UPDATE attempts SET violation_count = ?, updated_at = ? WHERE id = ?",
                (new_count, now, attempt_id),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.post("/api/attempts/{attempt_id}/terminate")
async def terminate_attempt(attempt_id: str, request: Request):
    reason = "Candidate exited the exam or closed the browser window during an active round."
    try:
        raw = await request.body()
        if raw:
            parsed = json.loads(raw.decode("utf-8"))
            if isinstance(parsed, dict) and parsed.get("reason"):
                reason = str(parsed["reason"])[:300]
    except Exception:
        pass

    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        if row["status"] == "COMPLETED":
            return _format_attempt_for_client(conn, row)

        now = utc_now_iso()
        if row["status"] != "TERMINATED":
            conn.execute(
                """
                INSERT INTO violations (attempt_id, violation_type, stage, details, created_at)
                VALUES (?, 'EXAM_EXIT', ?, ?, ?)
                """,
                (attempt_id, row["current_stage"], reason, now),
            )
            conn.execute(
                """
                UPDATE attempts
                SET status = 'TERMINATED', final_result = 'TERMINATED',
                    termination_reason = ?, overall_score = ?, updated_at = ?
                WHERE id = ?
                """,
                (reason, _compute_overall_score(dict(row)), now, attempt_id),
            )

        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.get("/api/admin/dashboard")
def admin_dashboard():
    with db_session() as conn:
        rows = conn.execute("SELECT * FROM attempts ORDER BY created_at DESC").fetchall()
        attempts = [_format_attempt_for_client(conn, r) for r in rows]

        total = len(attempts)
        eligible = sum(1 for a in attempts if a["resume_feedback"])
        apt_passed = sum(1 for a in attempts if a["aptitude_passed"] is True)
        apt_failed = sum(1 for a in attempts if a["aptitude_passed"] is False)
        cod_passed = sum(1 for a in attempts if a["coding_passed"] is True)
        cod_failed = sum(1 for a in attempts if a["coding_passed"] is False)
        hr_passed = sum(1 for a in attempts if a["hr_passed"] is True)
        hr_failed = sum(1 for a in attempts if a["hr_passed"] is False)
        final_passed = sum(1 for a in attempts if a["final_result"] == "PASS")
        final_failed = sum(1 for a in attempts if a["final_result"] in ("FAIL", "NOT_ELIGIBLE"))
        terminated = sum(1 for a in attempts if a["status"] == "TERMINATED")

        return {
            "summary": {
                "total_attempts": total,
                "eligible_candidates": eligible,
                "aptitude_passed": apt_passed,
                "aptitude_failed": apt_failed,
                "coding_passed": cod_passed,
                "coding_failed": cod_failed,
                "hr_passed": hr_passed,
                "hr_failed": hr_failed,
                "final_passed": final_passed,
                "final_failed": final_failed,
                "terminated_attempts": terminated,
            },
            "attempts": attempts,
        }


@app.post("/api/admin/attempts/{attempt_id}/authorize-resume")
def admin_authorize_resume(attempt_id: str):
    with db_session() as conn:
        row = _get_attempt_or_404(conn, attempt_id)
        if row["status"] != "TERMINATED":
            raise HTTPException(status_code=400, detail="Only TERMINATED attempts require resume authorization.")

        now = utc_now_iso()
        conn.execute(
            """
            UPDATE attempts
            SET status = 'IN_PROGRESS', final_result = NULL, termination_reason = NULL,
                violation_count = 0, admin_authorized_resume = 1, updated_at = ?
            WHERE id = ?
            """,
            (now, attempt_id),
        )
        updated = _get_attempt_or_404(conn, attempt_id)
        return _format_attempt_for_client(conn, updated)


@app.get("/api/admin/export")
def admin_export(format: str = "csv"):
    with db_session() as conn:
        rows = conn.execute("SELECT * FROM attempts ORDER BY created_at DESC").fetchall()
        records = []
        for r in rows:
            records.append({
                "attempt_id": r["id"],
                "domain": r["domain"],
                "resume_filename": r["resume_filename"],
                "resume_score": r["resume_score"],
                "resume_eligible": bool(r["resume_eligible"]),
                "aptitude_score": r["aptitude_score"],
                "aptitude_passed": None if r["aptitude_passed"] is None else bool(r["aptitude_passed"]),
                "coding_score": r["coding_score"],
                "coding_passed": None if r["coding_passed"] is None else bool(r["coding_passed"]),
                "hr_score": r["hr_score"],
                "hr_passed": None if r["hr_passed"] is None else bool(r["hr_passed"]),
                "overall_score": r["overall_score"],
                "final_result": r["final_result"] or r["status"],
                "status": r["status"],
                "violation_count": r["violation_count"],
                "termination_reason": r["termination_reason"] or "",
                "created_at": r["created_at"],
            })

    if format.lower() == "json":
        return JSONResponse(
            content={"exported_at": utc_now_iso(), "total": len(records), "results": records},
            headers={"Content-Disposition": 'attachment; filename="ai_interview_results.json"'},
        )

    output = io.StringIO()
    fieldnames = list(records[0].keys()) if records else [
        "attempt_id", "domain", "resume_filename", "resume_score", "resume_eligible",
        "aptitude_score", "aptitude_passed", "coding_score", "coding_passed",
        "hr_score", "hr_passed", "overall_score", "final_result", "status",
        "violation_count", "termination_reason", "created_at",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)
    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="ai_interview_results.csv"'},
    )
