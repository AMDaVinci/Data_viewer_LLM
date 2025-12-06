from typing import TYPE_CHECKING
from sqlalchemy import Integer, String, Boolean, LargeBinary, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base, IdIntPkMixin, CreateUpdateMixin

# Additional imports for relationships
if TYPE_CHECKING:
    from models import File, History


class User(Base, IdIntPkMixin, CreateUpdateMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    files = relationship("File", back_populates="owner")
    analyses = relationship("History", back_populates="user")
