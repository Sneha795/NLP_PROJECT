from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    is_admin: bool = False


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class AnalysisRequest(BaseModel):
    jd_mode: str = Field(description="upload | paste | generate")
    job_description: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None


class AnalysisSummary(BaseModel):
    id: str
    company: str
    role: str
    resume_match_score: float
    ats_score: float
    resume_strength: str
    created_at: datetime


class AdminStats(BaseModel):
    total_users: int
    total_analyses: int
    average_ats_score: float
    most_analyzed_companies: list[dict[str, Any]]
    most_searched_roles: list[dict[str, Any]]
    most_missing_skills: list[dict[str, Any]]
