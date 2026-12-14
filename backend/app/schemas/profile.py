"""Student profile and skill schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field

SUPPORTED_BRANCHES = [
    "Computer Science Engineering",
    "Artificial Intelligence and Machine Learning",
    "Information Technology",
    "Electronics and Communication",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Chemical Engineering",
    "Biotechnology",
    "BCA",
    "MCA",
    "BBA",
    "B.Com",
    "Other",
]

SKILL_CATEGORIES = [
    "programming_language",
    "technical_skill",
    "framework",
    "database",
    "tool",
    "soft_skill",
]


class SkillItem(BaseModel):
    id: Optional[int] = None
    category: str = Field(..., max_length=60)
    name: str = Field(..., min_length=1, max_length=100)
    proficiency: Optional[str] = Field(default="Intermediate", max_length=40)

    model_config = {"from_attributes": True}


class CareerPreferencesSchema(BaseModel):
    employment_types: List[str] = Field(default_factory=lambda: ["Internship", "Full-time"])
    work_modes: List[str] = Field(default_factory=lambda: ["Remote", "Hybrid", "Onsite"])
    preferred_countries: List[str] = Field(default_factory=lambda: ["India"])
    preferred_cities: List[str] = Field(default_factory=list)
    target_roles: List[str] = Field(default_factory=list)
    expected_salary: Optional[str] = None


class StudentProfileUpdate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    country: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    city: Optional[str] = Field(default=None, max_length=100)

    college_name: Optional[str] = Field(default=None, max_length=200)
    degree: Optional[str] = Field(default=None, max_length=120)
    branch: Optional[str] = Field(default=None, max_length=120)
    current_semester: Optional[int] = Field(default=None, ge=1, le=12)
    graduation_year: Optional[int] = Field(default=None, ge=1990, le=2035)
    cgpa_or_percentage: Optional[str] = Field(default=None, max_length=40)

    experience_level: str = Field(default="Fresher", max_length=40)
    years_of_experience: float = Field(default=0.0, ge=0.0, le=50.0)
    work_authorization: Optional[str] = Field(default=None, max_length=150)

    career_preferences: CareerPreferencesSchema = Field(
        default_factory=CareerPreferencesSchema
    )
    bio: Optional[str] = Field(default=None, max_length=2000)
    skills: List[SkillItem] = Field(default_factory=list)


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    country: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    college_name: Optional[str] = None
    degree: Optional[str] = None
    branch: Optional[str] = None
    current_semester: Optional[int] = None
    graduation_year: Optional[int] = None
    cgpa_or_percentage: Optional[str] = None
    experience_level: str
    years_of_experience: float
    work_authorization: Optional[str] = None
    career_preferences: dict
    bio: Optional[str] = None
    skills: List[SkillItem] = Field(default_factory=list)
    profile_completion_percentage: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
