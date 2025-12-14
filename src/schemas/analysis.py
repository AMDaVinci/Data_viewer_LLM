from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AnalysisBase(BaseModel):
    prompt: str


class AnalysisCreate(AnalysisBase):
    file_id: int


class AnalysisResponse(BaseModel):
    id: int
    file_id: int
    prompt: str
    analysis_result: str
    created_at: datetime
    user_username: str
    model_config = ConfigDict(from_attributes=True)


class AnalysisResult(BaseModel):
    analysis: AnalysisResponse
    summary: Optional[str] = None
