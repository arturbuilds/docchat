from pydantic import BaseModel, Field
from datetime import datetime

class DocumentResponse(BaseModel):
    id: int
    filename: str = Field(min_length=3)
    status: str = Field(min_length=3)
    collection_id: int
    created_at: datetime

    model_config = {'from_attributes': True}