from pydantic import BaseModel, Field
from datetime import datetime

class MessageCreate(BaseModel):
    content: str = Field(min_length=1)

class MessageResponse(BaseModel):
    id: int
    role: str = Field(min_length=3)
    content: str = Field(min_length=3)
    sources: str | None = Field(min_length=1)
    created_at: datetime

    model_config = {'from_attributes': True}