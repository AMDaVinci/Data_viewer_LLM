from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class VisualizationConfig(BaseModel):
    plot_type: str
    x_column: Optional[str] = None
    y_column: Optional[str] = None
    hue_column: Optional[str] = None
    palette: Optional[str] = "viridis"
    figsize: Optional[tuple] = (10, 6)


class VisualizationCreate(BaseModel):
    file_id: int
    config: VisualizationConfig


class VisualizationResponse(BaseModel):
    id: int
    file_id: int
    plot_type: str
    plot_url: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class DashboardStats(BaseModel):
    total_files: int
    total_analyses: int
    total_visualizations: int
    storage_used_mb: float
    recent_activity: List[Dict[str, Any]]
