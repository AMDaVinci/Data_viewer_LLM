from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from src import crud, schemas
from src.auth.auth import (
    authenticate_user,
    create_access_token,
    get_current_active_user,
)
from src.config import settings
from src.models.database import db_model

router = APIRouter(prefix=settings.api.v1.auth, tags=["Authentication"])


@router.post("/register", response_model=schemas.users.UserResponse)
async def register(
    user: schemas.users.UserCreate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
):
    """Регистрация нового пользователя"""
    # Проверяем существование пользователя
    db_user_email = await crud.users.get_user_by_email(session, email=user.email)
    if db_user_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    db_user_username = await crud.users.get_user_by_username(
        session, username=user.username
    )
    if db_user_username:
        raise HTTPException(status_code=400, detail="Username already taken")

    # Создаем пользователя
    db_user = await crud.users.create_user(session=session, user=user)

    return schemas.users.UserResponse(
        id=db_user.id,
        email=db_user.email,
        username=db_user.username,
        is_active=db_user.is_active,
        is_admin=db_user.is_admin,
        created_at=db_user.created_at,
    )


@router.post("/login", response_model=schemas.token.Token)
async def login(
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """Аутентификация пользователя"""
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=settings.jwt.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.users.UserResponse)
async def read_users_me(
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Получение информации о текущем пользователе"""
    return current_user


@router.put("/me", response_model=schemas.users.UserResponse)
async def update_user_me(
    user_update: schemas.users.UserUpdate,
    session: Annotated[AsyncSession, Depends(db_model.session_dependency)],
    current_user: schemas.users.UserResponse = Depends(get_current_active_user),
):
    """Обновление информации о пользователе"""
    # Проверяем уникальность email
    if user_update.email:
        existing_user = await crud.users.get_user_by_email(
            session, email=user_update.email
        )
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(status_code=400, detail="Email already registered")

    # Проверяем уникальность username
    if user_update.username:
        existing_user = await crud.users.get_user_by_username(
            session, username=user_update.username
        )
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(status_code=400, detail="Username already taken")

    updated_user = await crud.users.update_user(session, current_user.id, user_update)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")

    return updated_user
