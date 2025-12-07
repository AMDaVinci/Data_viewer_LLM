from typing import TYPE_CHECKING
from sqlalchemy import Integer, String, Boolean, LargeBinary, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base, IdIntPkMixin, CreateUpdateMixin

# Additional imports for relationships
if TYPE_CHECKING:
    from models import User, History


class File(Base, IdIntPkMixin, CreateUpdateMixin):
    __tablename__ = "files"

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Relationships
    owner = relationship("User", back_populates="files")
    analyses = relationship("History", back_populates="file")
    visualizations = relationship("Visualization", back_populates="file")
