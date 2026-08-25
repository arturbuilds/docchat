from pydantic import BaseModel, Field
from datetime import datetime

class ChatCreate(BaseModel):
    collection_id: int
    title: str = Field(min_length=3)

class ChatResponse(BaseModel):
    id: int
    title: str = Field(min_length=3)
    collection_id: int
    user_id: int
    created_at: datetime

    model_config = {'from_attributes': True}