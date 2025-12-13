from typing import Optional, List
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import analysis as m_analysis

async def create_analysis(
        session: AsyncSession,
        file_id: int,
        user_id: int,
        prompt: str,
        result: str
) -> m_analysis.AnalysisHistory:
    db_analysis = m_analysis.AnalysisHistory(
        file_id=file_id,
        user_id=user_id,
        prompt=prompt,
        analysis_result=result
    )
    session.add(db_analysis)
    await session.commit()
    await session.refresh(db_analysis)
    return db_analysis

async def get_user_analyses(
        session: AsyncSession,
        user_id: int,
        file_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 50
) -> List[m_analysis.AnalysisHistory]:
    stmt = select(m_analysis.AnalysisHistory).where(m_analysis.AnalysisHistory.user_id == user_id)

    if file_id is not None:
        stmt = stmt.where(m_analysis.AnalysisHistory.file_id == file_id)

    stmt = stmt.order_by(desc(m_analysis.AnalysisHistory.created_at)) \
        .offset(skip).limit(limit)

    result = await session.scalars(stmt)
    return list(result.all())