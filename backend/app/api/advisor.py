"""Conversational AI Career Advisor endpoints."""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.agents.career_advisor_agent import CareerAdvisorAgent
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.chat import ChatHistory
from app.models.company import Company
from app.models.job import Job
from app.models.profile import StudentProfile
from app.models.resume import ResumeAnalysis
from app.models.user import User
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse, ChatTurnResponse
from app.services.company_service import seed_companies_if_empty

router = APIRouter(prefix="/advisor", tags=["AI Career Advisor"])


@router.get("/history", response_model=List[ChatMessageResponse])
def get_chat_history(
    session_id: str = Query(default="default", max_length=80),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Fetch chat history for the authenticated user."""
    return (
        db.query(ChatHistory)
        .filter(
            ChatHistory.user_id == current_user.id,
            ChatHistory.session_id == session_id,
        )
        .order_by(ChatHistory.created_at.asc())
        .all()
    )


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_chat_history(
    session_id: str = Query(default="default", max_length=80),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Clear a chat session belonging to the authenticated user."""
    db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id,
        ChatHistory.session_id == session_id,
    ).delete()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/chat", response_model=ChatTurnResponse)
def send_chat_message(
    payload: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Process a Career Advisor question grounded in the user's profile, jobs, and authorized resume."""
    seed_companies_if_empty(db)
    profile = (
        db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    )
    recent_jobs = (
        db.query(Job)
        .filter(Job.is_active == True)  # noqa: E712
        .order_by(Job.last_verified_at.desc())
        .limit(10)
        .all()
    )
    companies = db.query(Company).limit(10).all()

    latest_analysis = None
    if payload.include_resume_context and current_user.ai_processing_consent:
        latest_analysis = (
            db.query(ResumeAnalysis)
            .filter(ResumeAnalysis.user_id == current_user.id)
            .order_by(ResumeAnalysis.created_at.desc())
            .first()
        )

    history = (
        db.query(ChatHistory)
        .filter(
            ChatHistory.user_id == current_user.id,
            ChatHistory.session_id == payload.session_id,
        )
        .order_by(ChatHistory.created_at.asc())
        .all()
    )

    user_turn = ChatHistory(
        user_id=current_user.id,
        session_id=payload.session_id,
        role="user",
        content=payload.message.strip(),
        context_metadata={"include_resume_context": payload.include_resume_context},
    )
    db.add(user_turn)
    db.flush()

    if payload.ai_consent and not current_user.ai_processing_consent:
        current_user.ai_processing_consent = True
        current_user.ai_consent_updated_at = datetime.now(timezone.utc)

    agent = CareerAdvisorAgent()
    use_gemini = bool(payload.ai_consent or current_user.ai_processing_consent)
    reply_text, follow_ups, provider = agent.respond(
        user_message=payload.message.strip(),
        profile=profile,
        recent_jobs=recent_jobs,
        recommended_companies=companies,
        latest_resume_analysis=latest_analysis,
        chat_history=history,
        use_gemini=use_gemini,
    )

    assistant_turn = ChatHistory(
        user_id=current_user.id,
        session_id=payload.session_id,
        role="assistant",
        content=reply_text,
        context_metadata={
            "follow_up_questions": follow_ups,
            "ai_provider_used": provider,
        },
    )
    db.add(assistant_turn)
    db.commit()
    db.refresh(user_turn)
    db.refresh(assistant_turn)

    return ChatTurnResponse(
        user_message=user_turn,
        assistant_message=assistant_turn,
        follow_up_questions=follow_ups,
        ai_provider_used=provider,
    )
