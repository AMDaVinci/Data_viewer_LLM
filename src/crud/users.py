from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from src.models import users as m_users
from src.schemas import users as s_users
from src.auth import auth
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

async def create_user(session: AsyncSession, user: s_users.UserCreate) -> m_users.User:
    hashed_password = auth.get_password_hash(user.password)
    db_user = m_users.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password
    )
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user

async def get_user_by_email(session: AsyncSession, email: str) -> Optional[m_users.User]:
    stmt = select(m_users.User).where(m_users.User.email == email)
    user = await session.scalar(stmt)
    return user

async def get_user_by_username(session: AsyncSession, username: str) -> Optional[m_users.User]:
    stmt = select(m_users.User).where(m_users.User.username == username)
    user = await session.scalar(stmt)
    return user

async def get_user(session: AsyncSession,user_id: int) -> Optional[m_users.User]:
    stmt = select(m_users.User).where(m_users.User.id == user_id)
    user = await session.scalar(stmt)
    return user

async def update_user(
        session: AsyncSession,
        user_id: int,
        user_update: s_users.UserUpdate
) -> Optional[m_users.User]:
    db_user = await get_user(session, user_id)
    if db_user:
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        await session.commit()
        await session.refresh()
    return db_user

