from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import ApplicationStatus


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    role: str = Field(min_length=1, max_length=200)
    job_url: str | None = None
    location: str | None = None
    salary_min_lpa: float | None = Field(default=None, ge=0)
    salary_max_lpa: float | None = Field(default=None, ge=0)
    status: ApplicationStatus = ApplicationStatus.applied
    date_applied: date = Field(default_factory=date.today)
    follow_up_date: date | None = None
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=200)
    role: str | None = Field(default=None, min_length=1, max_length=200)
    job_url: str | None = None
    location: str | None = None
    salary_min_lpa: float | None = Field(default=None, ge=0)
    salary_max_lpa: float | None = Field(default=None, ge=0)
    status: ApplicationStatus | None = None
    date_applied: date | None = None
    follow_up_date: date | None = None
    notes: str | None = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role: str
    job_url: str | None
    location: str | None
    salary_min_lpa: float | None
    salary_max_lpa: float | None
    status: ApplicationStatus
    date_applied: date
    follow_up_date: date | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class StatsOut(BaseModel):
    total_applications: int
    by_status: dict[str, int]
    response_rate_percent: float
    interviews: int
    offers: int
