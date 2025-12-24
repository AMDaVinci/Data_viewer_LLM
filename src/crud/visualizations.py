from typing import List, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import visualizations as m_visualizations


async def create_visualization(
    session: AsyncSession,
    file_id: int,
    user_id: int,
    plot_type: str,
    plot_path: str,
    plot_config: str,
) -> m_visualizations.Visualization:
    db_viz = m_visualizations.Visualization(
        file_id=file_id,
        user_id=user_id,
        plot_type=plot_type,
        plot_path=plot_path,
        plot_config=plot_config,
    )
    session.add(db_viz)
    await session.commit()
    await session.refresh(db_viz)
    return db_viz


async def get_user_visualizations(
    session: AsyncSession,
    user_id: int,
    file_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[m_visualizations.Visualization]:
    stmt = select(m_visualizations.Visualization).where(
        m_visualizations.Visualization.user_id == user_id
    )

    if file_id is not None:
        stmt = stmt.where(m_visualizations.Visualization.file_id == file_id)

    stmt = (
        stmt.order_by(desc(m_visualizations.Visualization.created_at))
        .offset(skip)
        .limit(limit)
    )

    result = await session.scalars(stmt)

    return list(result.all())
