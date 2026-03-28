from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql.functions import current_user
from app.database.database import get_db
from app.crud import crud
from app.models.models import User
from app.schemas.schemas import UserCreate, UserResponse
from app.service.service import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/",
            response_model=list[UserResponse],
            summary="Получить список всех пользователей",
            description="Возвращает список всех пользователей. Требует прав администратора.",
            responses={
                200: {"description": "Успешный ответ", "model": list[UserResponse]},
                401: {"description": "Не авторизован"},
            }
)
def get_users(db: Session = Depends(get_db)):
    """
    Возвращает всех пользователей.
    """

    return crud.get_users(db)

@router.get("/{user_id}",
            response_model=UserResponse,
            summary="Получить пользователя по ID",
            description="Возвращает информацию о пользователе. Доступно администраторам или самому пользователю.",
            responses={
                200: {"description": "Успешный ответ", "model": UserResponse},
                401: {"description": "Не авторизован"},
                404: {"description": "Пользователь не найден"}
            }
)
def read_user(user_id:int, db: Session = Depends(get_db)):
    """
    Возвращает пользователя по ID.
    """

    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/me", response_model=UserResponse,
            summary="Получить данные текущего пользователя",
            description="Возвращает информацию о пользователе, который авторизован по токену.",
            responses={
                200: {"description": "Успешный ответ", "model": UserResponse},
                401: {"description": "Не авторизован (токен отсутствует, недействителен или истёк)"}
            }
)
def read_user_me(current_users: User = Depends(get_current_user)):
    return {"id": current_users.id, "username": current_users.username, "email": current_users.email}