from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["admin", "agent"]


class AgentCreate(BaseModel):
    cpf: str = Field(min_length=11, max_length=14)
    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    role: Role = "agent"


class AgentUpdate(BaseModel):
    active: bool | None = None
    role: Role | None = None


class AgentOut(BaseModel):
    id: int
    person_id: int
    full_name: str
    role: str
    active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
