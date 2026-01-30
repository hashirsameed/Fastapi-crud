from datetime import datetime
from pydantic import BaseModel, ConfigDict
from fastapi_users import schemas
import uuid

class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    caption: str | None = None
    url: str
    file_type: str
    file_name: str
    created_at: datetime

class PostCreate(BaseModel):
    title: str
    content: str

class UserRead(schemas.BaseUser[uuid.UUID]):
    pass

class UserCreate(schemas.BaseUserCreate):
    pass

class UserUpdate(schemas.BaseUserUpdate):
    pass