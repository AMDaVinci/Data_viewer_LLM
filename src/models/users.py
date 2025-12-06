from sqlalchemy import Integer, String, Boolean, LargeBinary, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base, IdIntPkMixin, CreateUpdateMixin

class User(Base, IdIntPkMixin, CreateUpdateMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)