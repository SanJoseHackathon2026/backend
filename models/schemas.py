from pydantic import BaseModel


class SignupRequest(BaseModel):
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str


class AnalysisResponse(BaseModel):
    id: int
    user_id: int
    created_at: str
    head_ratio: float | None
    upper_ratio: float | None
    lower_ratio: float | None
    leg_ratio: float | None
    shoulder_hip_ratio: float | None
    body_type: str | None
    ai_result: str | None
