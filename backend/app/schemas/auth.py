from pydantic import BaseModel, field_validator


class RegisterRequest(BaseModel):
    name: str
    phone: str
    password: str
    role: str  # 'farmer' | 'official' | 'admin'
    language: str = "hi"

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed = {"farmer", "official", "admin"}
        if v not in allowed:
            raise ValueError(f"role must be one of {allowed}")
        return v


class LoginRequest(BaseModel):
    phone: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: str
    name: str
