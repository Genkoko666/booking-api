from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.crud import crud
from app.database.database import get_db
from app.models.models import User
from app.schemas.schemas import ResourcesCreate, ResourcesResponse
from app.service.service import get_current_user


router = APIRouter(
    prefix="/resources",
    tags=["resources"],
)

@router.get("/",
            response_model=list[ResourcesResponse],
            summary="Получить список всех ресурсов",
            description="Возвращает список всех доступных ресурсов (без авторизации).",
            responses={
                200: {"description": "Успешный ответ", "model": list[ResourcesResponse]}
            }
)
def get_all_resource(db: Session = Depends(get_db)):

    """Возвращает все ресурсы."""

    return crud.get_resources(db)

@router.get("/{resource_id}",
            response_model=ResourcesResponse,
            summary="Получить ресурс по ID",
            description="Возвращает информацию о конкретном ресурсе.",
            responses={
                200: {"description": "Успешный ответ", "model": ResourcesResponse},
                404: {"description": "Ресурс не найден"}
            }
)
def get_resource(resource_id: int, db: Session = Depends(get_db)):

    """Возвращает ресурс по его ID."""

    resource = crud.get_resource(db, resource_id=resource_id)
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    return resource

@router.post("/", response_model=ResourcesResponse,
             summary="Создать новый ресурс",
             description="Создаёт ресурс (комнату, оборудование) от имени текущего пользователя. Поле owner_id заполняется автоматически.",
             responses={
                 201: {"description": "Ресурс успешно создан", "model": ResourcesResponse},
                 401: {"description": "Не авторизован"},
                 422: {"description": "Ошибка валидации"}
             }
)
def create_resource(
        resource: ResourcesCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        Создаёт новый ресурс.

        - **name**: название ресурса
        - **capacity**: вместимость (количество мест)
        """

    return crud.create_resource(db, resource=resource, owner_id=current_user.id)

@router.delete("/{resource_id}",
               response_model=ResourcesResponse,
               summary="Удалить ресурс",
               description="Удаляет ресурс. Доступно только владельцу ресурса или администратору.",
               responses={
                   200: {"description": "Ресурс успешно удалён", "model": ResourcesResponse},
                   401: {"description": "Не авторизован"},
                   403: {"description": "Недостаточно прав (не владелец и не администратор)"},
                   404: {"description": "Ресурс не найден"}
               }
)
def delete_resource(
        resource_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
       Удаляет ресурс по ID.
       Права: владелец ресурса или администратор.
       """

    resource = crud.delete_resource(db, resource_id=resource_id, current_user=current_user)
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    return resource
