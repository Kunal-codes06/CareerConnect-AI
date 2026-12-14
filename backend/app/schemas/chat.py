"""Conversational AI Career Advisor schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: str = Field(default="default", max_length=80)
    include_resume_context: bool = False
    ai_consent: bool = False


class ChatMessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    content: str
    context_metadata: dict = Field(default_factory=dict)
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatTurnResponse(BaseModel):
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse
    follow_up_questions: List[str] = Field(default_factory=list)
    ai_provider_used: str
