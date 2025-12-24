from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.database import Base
from src.models.mixins import CreateUpdateMixin, IdIntPkMixin

# Additional imports for relationships
if TYPE_CHECKING:
    from models import User, History


class File(Base, IdIntPkMixin, CreateUpdateMixin):
    __tablename__ = "files"

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Relationships
    owner = relationship("User", back_populates="files")
    analyses = relationship("AnalysisHistory", back_populates="file")
    visualizations = relationship("Visualization", back_populates="file")
