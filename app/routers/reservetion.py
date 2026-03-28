from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.models import User
from app.crud import crud
from app.schemas.schemas import ReservationsCreate, ReservationsResponse
from app.service.service import get_current_user

router = APIRouter(
    prefix="/reservation",
    tags=["reservation"]
)

@router.post("/", response_model=ReservationsResponse,
             summary="Создать бронирование",
             description="Создаёт бронирование для текущего пользователя. Проверяет, что время не пересекается с существующими бронями.",
             responses={
                 201: {"description": "Бронирование создано", "model": ReservationsResponse},
                 401: {"description": "Не авторизован"},
                 404: {"description": "Ресурс не найден"},
                 409: {"description": "Время уже занято"},
                 422: {"description": "Ошибка валидации данных (некорректное время и т.п.)"}
             }
)
def create_reservation(
        reservation: ReservationsCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
    Создаёт бронирование.

    - **resource_id**: ID ресурса (обязательно)
    - **start_date**: дата и время начала бронирования
    - **end_date**: дата и время окончания бронирования

    Пользователь определяется автоматически по токену.
    """
    new_reservation, error = crud.create_reservation(
        db, reservation, current_user.id
    )
    if error:
        if error == "Resource not found":
            raise HTTPException(status_code=404, detail=error)
        if error == "Time slot already booked":
            raise HTTPException(status_code=409, detail=error)
        raise HTTPException(status_code=400, detail=error)

    return new_reservation

@router.get("/", response_model=list[ReservationsResponse])
def read_reservations(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Возвращает список броней пользователя."""

    reservations = crud.get_user_reservations(db, current_user.id)
    return reservations

@router.get("/{user_id}", response_model=list[ReservationsResponse],
            summary="Получить брони пользователя по ID (только админ)",
            description="Возвращает список бронирований указанного пользователя. Доступно только администраторам.",
            responses={
                200: {"description": "Успешный ответ", "model": list[ReservationsResponse]},
                401: {"description": "Не авторизован"},
                403: {"description": "Недостаточно прав (требуется администратор)"}
            }
)
def get_user_reservation(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        Получает бронирования пользователя по его ID.
        Доступно только для администраторов.
        """

    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin required")

    reservation = crud.get_user_reservations(db, user_id)
    return reservation