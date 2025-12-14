from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class FileBase(BaseModel):
    original_filename: str
    file_type: str


class FileCreate(FileBase):
    pass


class FileInfo(FileBase):
    id: int
    filename: str
    file_size: Optional[int] = None
    upload_date: datetime
    owner_username: str
    model_config = ConfigDict(from_attributes=True)
