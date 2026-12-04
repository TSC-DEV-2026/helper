from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    cpf: str = Field(min_length=11, max_length=14)
    password: str = Field(min_length=1, max_length=72)


class RefreshIn(BaseModel):
    refresh_token: str | None = None


class ForgotIn(BaseModel):
    email: EmailStr


class ResetIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)
    new_password: str = Field(min_length=8, max_length=72)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)


class SessionOut(BaseModel):
    person_id: int
    full_name: str
    email: str
    cpf: str
    role: str
