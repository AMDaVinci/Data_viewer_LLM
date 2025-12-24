from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src import crud, schemas
from src.auth.auth import get_current_active_user
from src.config import settings
from src.models.database import db_model
from src.services.file_processor import FileProcessor
from src.services.llm import OllamaService

router = APIRouter(prefix=settings.api.v1.analysis, tags=["File Analysis"])
file_processor = FileProcessor()
ollama_service = OllamaService()


@router.post("/", response_model=schemas.analysis.AnalysisResult)
async def analyze_file(
    analysis_request: schemas.analysis.AnalysisCreate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Analyze uploaded file using LLM"""
    # Get file from database
    db_file = await crud.files.get_file(
        session, analysis_request.file_id, current_user.id
    )
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Read file
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Generate prompt
        prompt = file_processor.generate_prompt_from_data(df, analysis_request.prompt)

        # Get analysis from LLM
        analysis_result = await ollama_service.generate_response(prompt)

        # Save to database
        db_analysis = await crud.analysis.create_analysis(
            session=session,
            file_id=analysis_request.file_id,
            user_id=current_user.id,
            prompt=analysis_request.prompt,
            result=analysis_result,
        )

        # Generate summary
        summary = f"Analyzed {db_file.original_filename} ({df.shape[0]} rows × {df.shape[1]} columns)"

        return schemas.analysis.AnalysisResult(
            analysis=schemas.analysis.AnalysisResponse(
                id=db_analysis.id,
                file_id=db_analysis.file_id,
                prompt=db_analysis.prompt,
                analysis_result=db_analysis.analysis_result,
                created_at=db_analysis.created_at,
                user_username=current_user.username,
            ),
            summary=summary,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing file: {str(e)}")


@router.post("/quick")
async def quick_analyze(
    analysis_request: schemas.analysis.AnalysisCreate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Quick analysis with basic statistics"""
    db_file = await crud.files.get_file(
        session, analysis_request.file_id, current_user.id
    )
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        df = file_processor.read_file(db_file.file_path, db_file.file_type)

        # Basic statistics
        stats = {
            "file_info": {
                "filename": db_file.original_filename,
                "rows": len(df),
                "columns": len(df.columns),
                "file_size_mb": round(db_file.file_size / (1024 * 1024), 2)
                if db_file.file_size
                else None,
            },
            "column_types": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "basic_stats": df.describe().to_dict() if len(df) > 0 else {},
            "sample": df.head(5).to_dict(orient="records"),
            "column_info": [
                {
                    "name": col,
                    "type": str(df[col].dtype),
                    "unique_values": int(df[col].nunique())
                    if df[col].dtype == "object"
                    else None,
                    "missing": int(df[col].isnull().sum()),
                }
                for col in df.columns
            ],
        }

        return stats

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history", response_model=List[schemas.analysis.AnalysisResponse])
async def get_analysis_history(
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    file_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Get analysis history"""
    analyses = await crud.analysis.get_user_analyses(
        session, current_user.id, file_id=file_id, skip=skip, limit=limit
    )

    # Convert to response model
    result = []
    for analysis in analyses:
        result.append(
            schemas.analysis.AnalysisResponse(
                id=analysis.id,
                file_id=analysis.file_id,
                prompt=analysis.prompt,
                analysis_result=analysis.analysis_result,
                created_at=analysis.created_at,
                user_username=analysis.user.username,
            )
        )

    return result
