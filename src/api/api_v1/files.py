import os
import shutil
from datetime import datetime
from typing import Annotated, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from src import crud, schemas
from src.auth.auth import get_current_active_user
from src.config import settings
from src.models.database import db_model

router = APIRouter(prefix=settings.api.v1.files, tags=["File Operations"])

# Ensure upload directory exists
os.makedirs(settings.directories.upload_dir, exist_ok=True)


@router.post("/upload", response_model=schemas.files.FileInfo)
async def upload_file(
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    file: UploadFile = File(...),
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Upload a file for analysis"""
    # Validate file type
    allowed_types = {"csv", "xlsx", "json"}
    file_ext = file.filename.split(".")[-1].lower()

    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=400, detail=f"File type not supported. Allowed: {allowed_types}"
        )

    # Create unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_filename = f"user_{current_user.id}_{timestamp}_{file.filename}"
    file_path = os.path.join(settings.directories.upload_dir, unique_filename)

    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get file size
        file_size = os.path.getsize(file_path)

        # Create file record in database
        file_data = schemas.files.FileCreate(
            original_filename=file.filename, file_type=file_ext
        )

        db_file = await crud.files.create_file(
            session, file_data, file_path, unique_filename, file_size, current_user.id
        )

        return schemas.files.FileInfo(
            id=db_file.id,
            filename=db_file.filename,
            original_filename=db_file.original_filename,
            file_type=db_file.file_type,
            file_size=db_file.file_size,
            upload_date=db_file.created_at,
            owner_username=current_user.username,
        )

    except Exception as e:
        # Clean up if error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.get("/", response_model=List[schemas.files.FileInfo])
async def get_uploaded_files(
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    skip: int = 0,
    limit: int = 100,
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Get list of uploaded files"""
    files = await crud.files.get_user_files(
        session, current_user.id, skip=skip, limit=limit
    )

    # Convert to response model
    result = []
    for file in files:
        result.append(
            schemas.files.FileInfo(
                id=file.id,
                filename=file.filename,
                original_filename=file.original_filename,
                file_type=file.file_type,
                file_size=file.file_size,
                upload_date=file.created_at,
                owner_username=file.owner.username,
            )
        )

    return result


@router.get("/{file_id}", response_model=schemas.files.FileInfo)
async def get_file(
    file_id: int,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Get specific file by ID"""
    db_file = await crud.files.get_file(session, file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    return schemas.files.FileInfo(
        id=db_file.id,
        filename=db_file.filename,
        original_filename=db_file.original_filename,
        file_type=db_file.file_type,
        file_size=db_file.file_size,
        upload_date=db_file.created_at,
        owner_username=db_file.owner.username,
    )


@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Delete a file and its analyses"""
    db_file = await crud.files.get_file(session, file_id, current_user.id)
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Delete physical file
        if os.path.exists(db_file.file_path):
            os.remove(db_file.file_path)

        # Delete from database
        if await crud.files.delete_file(session, file_id, current_user.id):
            return {"message": "File deleted successfully"}
        else:
            raise HTTPException(
                status_code=500, detail="Error deleting file from database"
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")
