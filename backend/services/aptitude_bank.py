import random
from typing import Any

APTITUDE_BANK: list[dict[str, Any]] = [
    # Quantitative Aptitude (10 questions -> 4 sampled per test)
    {
        "id": "Q1",
        "category": "Quantitative Aptitude",
        "question": "A student scores 72% in an exam of 250 marks. How many marks did the student obtain?",
        "options": ["170", "180", "185", "190"],
        "answer_index": 1,
    },
    {
        "id": "Q2",
        "category": "Quantitative Aptitude",
        "question": "A train 150 meters long passes a pole in 15 seconds. What is the speed of the train in km/hr?",
        "options": ["30 km/hr", "36 km/hr", "40 km/hr", "45 km/hr"],
        "answer_index": 1,
    },
    {
        "id": "Q3",
        "category": "Quantitative Aptitude",
        "question": "If 12 workers can complete a task in 10 days, how many days will 15 workers take to complete the same task?",
        "options": ["6 days", "7 days", "8 days", "9 days"],
        "answer_index": 2,
    },
    {
        "id": "Q4",
        "category": "Quantitative Aptitude",
        "question": "The average of 5 consecutive even numbers is 24. What is the largest of these numbers?",
        "options": ["26", "28", "30", "32"],
        "answer_index": 1,
    },
    {
        "id": "Q5",
        "category": "Quantitative Aptitude",
        "question": "An item bought for ₹800 is sold at a profit of 15%. What is the selling price?",
        "options": ["₹900", "₹910", "₹920", "₹940"],
        "answer_index": 2,
    },
    {
        "id": "Q6",
        "category": "Quantitative Aptitude",
        "question": "What is the simple interest on ₹5,000 at 8% per annum for 3 years?",
        "options": ["₹1,000", "₹1,200", "₹1,250", "₹1,500"],
        "answer_index": 1,
    },
    {
        "id": "Q7",
        "category": "Quantitative Aptitude",
        "question": "Two numbers are in the ratio 3:5 and their sum is 96. Find the larger number.",
        "options": ["36", "48", "60", "64"],
        "answer_index": 2,
    },
    {
        "id": "Q8",
        "category": "Quantitative Aptitude",
        "question": "A can finish a work in 12 days and B in 18 days. Working together, in how many days can they finish it?",
        "options": ["6.5 days", "7.2 days", "8.0 days", "9.0 days"],
        "answer_index": 1,
    },
    # Logical Reasoning (8 questions -> 3 sampled per test)
    {
        "id": "L1",
        "category": "Logical Reasoning",
        "question": "Find the next number in the series: 3, 7, 15, 31, 63, ?",
        "options": ["95", "125", "127", "131"],
        "answer_index": 2,
    },
    {
        "id": "L2",
        "category": "Logical Reasoning",
        "question": "If COMPUTER is coded as RFUVQNPC, how is PRINTER coded in a similar reverse+1 shift? Wait: let's check simple coding: If CODE is DPEF, then JAVA is:",
        "options": ["KBWB", "KBWC", "JBWB", "KCWB"],
        "answer_index": 0,
    },
    {
        "id": "L3",
        "category": "Logical Reasoning",
        "question": "Pointing to a photograph, Arun said, 'She is the daughter of my grandfather's only son.' How is the girl in the photograph related to Arun?",
        "options": ["Cousin", "Sister", "Aunt", "Niece"],
        "answer_index": 1,
    },
    {
        "id": "L4",
        "category": "Logical Reasoning",
        "question": "Statements: All servers are machines. Some machines are fast. Conclusion I: Some servers are fast. Conclusion II: All machines are servers.",
        "options": [
            "Only Conclusion I follows",
            "Only Conclusion II follows",
            "Both I and II follow",
            "Neither I nor II follows",
        ],
        "answer_index": 3,
    },
    {
        "id": "L5",
        "category": "Logical Reasoning",
        "question": "Rohan walks 10 m North, turns right and walks 6 m, then turns right and walks 10 m. How far and in which direction is he from the start?",
        "options": ["6 m East", "6 m West", "10 m North", "16 m East"],
        "answer_index": 0,
    },
    {
        "id": "L6",
        "category": "Logical Reasoning",
        "question": "Find the odd one out: 16, 25, 36, 48, 64",
        "options": ["25", "36", "48", "64"],
        "answer_index": 2,
    },
    {
        "id": "L7",
        "category": "Logical Reasoning",
        "question": "In a row of 35 students, Priya is 14th from the left. What is her position from the right?",
        "options": ["21st", "22nd", "23rd", "20th"],
        "answer_index": 1,
    },
    # Verbal Ability (8 questions -> 3 sampled per test)
    {
        "id": "V1",
        "category": "Verbal Ability",
        "question": "Choose the word most similar in meaning (synonym) to 'CONCISE':",
        "options": ["Lengthy", "Brief", "Vague", "Complex"],
        "answer_index": 1,
    },
    {
        "id": "V2",
        "category": "Verbal Ability",
        "question": "Choose the word opposite in meaning (antonym) to 'OPTIMISTIC':",
        "options": ["Hopeful", "Pessimistic", "Cheerful", "Confident"],
        "answer_index": 1,
    },
    {
        "id": "V3",
        "category": "Verbal Ability",
        "question": "Fill in the blank: Neither the manager nor the team members ___ aware of the schedule change.",
        "options": ["was", "were", "is", "has been"],
        "answer_index": 1,
    },
    {
        "id": "V4",
        "category": "Verbal Ability",
        "question": "Identify the correctly spelled word:",
        "options": ["Accomodate", "Acommodate", "Accommodate", "Accommodatte"],
        "answer_index": 2,
    },
    {
        "id": "V5",
        "category": "Verbal Ability",
        "question": "Choose the sentence that is grammatically correct:",
        "options": [
            "She has been working here since three years.",
            "She has been working here for three years.",
            "She is working here since three years.",
            "She worked here since three years.",
        ],
        "answer_index": 1,
    },
    {
        "id": "V6",
        "category": "Verbal Ability",
        "question": "What does the idiom 'to hit the nail on the head' mean?",
        "options": [
            "To make a careless mistake",
            "To describe something exactly right",
            "To postpone an important task",
            "To argue without evidence",
        ],
        "answer_index": 1,
    },
    {
        "id": "V7",
        "category": "Verbal Ability",
        "question": "Fill in the blank: The committee insisted ___ reviewing all test reports before deployment.",
        "options": ["at", "for", "on", "with"],
        "answer_index": 2,
    },
]

# Clean up L2 wording cleanly before saving
for _q in APTITUDE_BANK:
    if _q["id"] == "L2":
        _q["question"] = "In a certain code language, CODE is written as DPEF. How is JAVA written in that code?"


def generate_aptitude_questions() -> list[dict[str, Any]]:
    """Select 10 balanced MCQs: 4 Quantitative, 3 Logical, 3 Verbal."""
    quant = [q for q in APTITUDE_BANK if q["category"] == "Quantitative Aptitude"]
    logic = [q for q in APTITUDE_BANK if q["category"] == "Logical Reasoning"]
    verbal = [q for q in APTITUDE_BANK if q["category"] == "Verbal Ability"]

    selected = (
        random.sample(quant, 4)
        + random.sample(logic, 3)
        + random.sample(verbal, 3)
    )
    return selected


def sanitize_questions_for_client(questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Strip answer_index before sending questions to the frontend."""
    return [
        {
            "id": q["id"],
            "category": q["category"],
            "question": q["question"],
            "options": q["options"],
        }
        for q in questions
    ]


def evaluate_aptitude(questions: list[dict[str, Any]], answers: dict[str, int | None]) -> dict[str, Any]:
    """Grade 10 MCQs and compute category-wise breakdown. Passing threshold: 60%."""
    total = len(questions)
    correct = 0
    category_stats: dict[str, dict[str, int]] = {}
    details = []

    for q in questions:
        cat = q["category"]
        if cat not in category_stats:
            category_stats[cat] = {"correct": 0, "total": 0}
        category_stats[cat]["total"] += 1

        chosen = answers.get(q["id"])
        is_correct = chosen is not None and int(chosen) == int(q["answer_index"])
        if is_correct:
            correct += 1
            category_stats[cat]["correct"] += 1

        details.append({
            "id": q["id"],
            "category": cat,
            "chosen_index": chosen,
            "correct_index": q["answer_index"],
            "is_correct": is_correct,
        })

    score = round((correct / total) * 100.0, 1) if total > 0 else 0.0
    passed = score >= 60.0

    weak_areas = [
        cat for cat, st in category_stats.items()
        if st["total"] > 0 and (st["correct"] / st["total"]) < 0.6
    ]
    if passed:
        summary = (
            f"Passed Aptitude Round with {correct}/{total} ({score}%). "
            + ("Strong performance across all three sections." if not weak_areas else f"Recommended to sharpen: {', '.join(weak_areas)}.")
        )
    else:
        summary = (
            f"Scored {correct}/{total} ({score}%), below the 60% cutoff. "
            f"Focus areas for improvement: {', '.join(weak_areas) if weak_areas else 'overall speed and accuracy'}."
        )

    return {
        "score": score,
        "correct_count": correct,
        "total_questions": total,
        "passed": passed,
        "threshold": 60,
        "category_breakdown": category_stats,
        "summary": summary,
        "details": details,
    }
