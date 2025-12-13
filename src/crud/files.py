from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import files as m_files
from src.schemas import files as s_files

async def create_file(
        session: AsyncSession,
        file_data: s_files.FileCreate,
        file_path: str,
        filename: str,
        file_size: int,
        user_id: int
) -> m_files.File:
    db_file = m_files.File(
        filename=filename,
        original_filename=file_data.original_filename,
        file_type=file_data.file_type,
        file_path=file_path,
        file_size=file_size,
        user_id=user_id
    )
    session.add(db_file)
    await session.commit()
    await session.refresh(db_file)
    return db_file

async def get_file(
        session: AsyncSession,
        file_id: int,
        user_id: Optional[int] = None
) ->Optional[m_files.File]:
    stmt = select(m_files.File).where(m_files.File.id == file_id)
    if user_id:
        stmt = select(m_files.File).where(m_files.File.id == file_id, m_files.File.user_id == user_id)
    db_file = await session.scalar(stmt)
    return db_file

async def get_user_files(
        session: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 50
) -> List[m_files.File]:
    stmt = select(m_files.File)\
        .where(m_files.File.user_id == user_id)\
        .order_by(desc(m_files.File.created_at))\
        .offset(skip).limit(limit)
    result = await session.scalars(stmt)
    return list(result.all())

async def delete_file(
        session: AsyncSession,
        file_id: int,
        user_id: int
) -> bool:
    db_file = await get_file(session, file_id, user_id)
    if db_file:
        await session.delete(db_file)
        await session.commit()
        return True
    return False

