from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from services.quiz_service import (
    get_quiz_categories, get_quiz_questions, grade_quiz_submission
)

router = APIRouter(prefix="/quiz", tags=["Scam Awareness Quiz"])


class AnswerItem(BaseModel):
    question_id: int
    selected_answer: int


class SubmitQuizRequest(BaseModel):
    answers: List[AnswerItem]


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)):
    """Returns all available quiz topic categories."""
    categories = get_quiz_categories(db)
    return {"categories": categories}


@router.get("/questions")
def get_questions(
    category: Optional[str] = Query(None, description="Category filter (e.g. 'UPI & Payment Fraud')"),
    difficulty: Optional[str] = Query(None, description="Difficulty filter: Beginner, Intermediate, Advanced"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Retrieves practice questions without exposing answers."""
    questions = get_quiz_questions(db, category=category, difficulty=difficulty, limit=limit)
    return {"questions": questions}


@router.post("/submit")
def submit_quiz(req: SubmitQuizRequest, db: Session = Depends(get_db)):
    """
    Submits user answers for instant grading, provides score breakdown,
    awards cyber awareness badges, and returns clear explanations for each question.
    """
    answers_dicts = [{"question_id": a.question_id, "selected_answer": a.selected_answer} for a in req.answers]
    result = grade_quiz_submission(db, answers_dicts)
    return result

