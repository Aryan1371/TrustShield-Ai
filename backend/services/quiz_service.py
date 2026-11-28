import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from database import QuizQuestion


def get_quiz_categories(db: Session) -> List[str]:
    """Returns distinct quiz categories."""
    categories = db.query(QuizQuestion.category).distinct().all()
    return [c[0] for c in categories if c[0]]


def get_quiz_questions(
    db: Session,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """Retrieves quiz questions filtered by category and difficulty, omitting the correct answer index."""
    query = db.query(QuizQuestion)
    if category and category.lower() != "all":
        query = query.filter(QuizQuestion.category == category)
    if difficulty and difficulty.lower() != "all":
        query = query.filter(QuizQuestion.difficulty == difficulty)

    questions = query.limit(limit).all()
    result = []
    for q in questions:
        try:
            opts = json.loads(q.options)
        except Exception:
            opts = []
        result.append({
            "id": q.id,
            "category": q.category,
            "difficulty": q.difficulty,
            "question": q.question,
            "options": opts,
        })
    return result


def grade_quiz_submission(db: Session, answers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Grades user answers against stored correct choices.
    Calculates score, percentage, earned badge, and detailed question breakdowns.
    """
    total = len(answers)
    if total == 0:
        return {
            "score": 0,
            "total": 0,
            "percentage": 0,
            "badge": "Beginner",
            "breakdown": []
        }

    correct_count = 0
    breakdown = []

    for item in answers:
        q_id = item.get("question_id")
        selected = item.get("selected_answer")

        question = db.query(QuizQuestion).filter(QuizQuestion.id == q_id).first()
        if not question:
            continue

        try:
            options_list = json.loads(question.options)
        except Exception:
            options_list = []

        is_correct = (selected == question.correct_answer)
        if is_correct:
            correct_count += 1

        breakdown.append({
            "question_id": question.id,
            "question": question.question,
            "category": question.category,
            "difficulty": question.difficulty,
            "options": options_list,
            "selected_answer": selected,
            "correct_answer": question.correct_answer,
            "is_correct": is_correct,
            "explanation": question.explanation
        })

    percentage = round((correct_count / total) * 100) if total > 0 else 0

    if percentage >= 85:
        badge = "Cyber Sentinel (Elite)"
        badge_description = "Outstanding cyber awareness! You can effortlessly identify sophisticated phishing and extortion scams."
    elif percentage >= 60:
        badge = "Shield Defender (Intermediate)"
        badge_description = "Good security reflexes. Continue sharpening your skills on deceptive links and smishing."
    else:
        badge = "Cyber Rookie (Novice)"
        badge_description = "Keep learning! Familiarize yourself with the Golden Rule: Never share your UPI PIN or OTP."

    return {
        "score": correct_count,
        "total": total,
        "percentage": percentage,
        "badge": badge,
        "badge_description": badge_description,
        "breakdown": breakdown
    }

