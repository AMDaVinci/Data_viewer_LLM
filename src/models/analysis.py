from typing import TYPE_CHECKING
from sqlalchemy import Integer, String, Boolean, LargeBinary, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base, IdIntPkMixin, CreateUpdateMixin

# Additional imports for relationships
if TYPE_CHECKING:
    from models import User, File

class AnalysisHistory(Base, IdIntPkMixin,CreateUpdateMixin):
    __tablename__ = "analysis_history"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    file_id: Mapped[int] = mapped_column(Integer, ForeignKey("files.id", ondelete="CASCADE"))
    prompt:Mapped[str] = mapped_column(Text, nullable=False)
    analysis_result: Mapped[str] = mapped_column(Text, nullable=False)

    #Relationships
    file = relationship("File", back_populates="analyses")
    user = relationship("User", back_populates="analyses")