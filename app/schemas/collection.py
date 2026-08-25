from pydantic import BaseModel, Field
from datetime import datetime

class CollectionCreate(BaseModel):
    name: str = Field(min_length=3)

class CollectionResponse(BaseModel):
    id: int
    name: str = Field(min_length=3)
    user_id: int
    created_at: datetime

    model_config = {'from_attributes': True}