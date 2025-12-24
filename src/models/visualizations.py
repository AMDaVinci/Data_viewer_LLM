from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.models.database import Base
from src.models.mixins import CreateUpdateMixin, IdIntPkMixin

# Additional imports for relationships
if TYPE_CHECKING:
    pass


class Visualization(Base, IdIntPkMixin, CreateUpdateMixin):
    __tablename__ = "visualizations"

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    file_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("files.id", ondelete="CASCADE")
    )
    plot_type: Mapped[str] = mapped_column(String(50), nullable=False)
    plot_path: Mapped[str] = mapped_column(String(500), nullable=False)
    plot_config: Mapped[str] = mapped_column(Text)

    # Relationships
    file = relationship("File", back_populates="visualizations")
    user = relationship("User")
