from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models.models import User
from app.database.database import get_db
from app.schemas.schemas import UserCreate, UserResponse
from app.service.service import verify_password, create_access_token
from fastapi.security import OAuth2PasswordRequestForm
from app.crud import crud


router = APIRouter(prefix="/auth", tags=["auth"])
@router.post("/register",
             response_model=UserResponse,
             summary="Регистрация нового пользователя",
             description="Создаёт пользователя с переданными email, username и паролем. Пароль хешируется.",
             responses={
                 201: {"description": "Пользователь успешно создан", "model": UserResponse},
                 409: {"description": "Пользователь с таким email уже существует"},
                 422: {"description": "Ошибка валидации данных"}
             }
)
def user_register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Регистрирует нового пользователя.

    - **email**: должен быть валидным email-адресом
    - **username**: уникальное имя пользователя
    - **password**: пароль (будет хеширован)
    """
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    new_user = crud.create_user(db, user)
    return new_user

@router.post("/login",
             summary="Логин пользователя",
             description="Аутентификация по email и паролю. Возвращает JWT токен.",
             responses={
                 200: {
                     "description": "Успешный вход",
                     "content": {
                         "application/json": {
                             "example": {"access_token": "eyJhbGc...", "token_type": "bearer"}
                         }
                     }
                 },
                 401: {"description": "Неверный email или пароль"},
                 422: {"description": "Ошибка валидации (не передан email или пароль)"}
             }
)
def login(form_data: OAuth2PasswordRequestForm = Depends(),
          db: Session = Depends(get_db)
):
    """
    Получает email и пароль (в поле username ожидается email).

    - **username**: email пользователя
    - **password**: пароль
    """

    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}