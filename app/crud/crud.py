from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
from app.models.models import User, Reservation, Resources
from app.schemas.schemas import UserCreate, ResourcesCreate, ResourcesUpdate, ReservationsCreate
from app.service.service import get_hashed_password



#Users CRUD

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_users(db: Session):
    return db.query(User).all()

def create_user(db: Session, user: UserCreate):
    hashed_password = get_hashed_password(user.password)
    user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,

    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def update_user(db: Session,user_id: int, user: UserCreate) -> User | None:
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.username is not None:
        db_user.username = user.username
    if user.email is not None:
        db_user.email = user.email
    if user.password is not None:
        hashed_password = get_hashed_password(user.password)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    db.delete(user)
    db.commit()
    return user


#Resources CRUD

def get_resource(db: Session, resource_id: int):
    return db.query(Resources).filter(Resources.id == resource_id).first()

def get_resources(db: Session):
    return db. query(Resources).all()

def create_resource(db: Session, resource: ResourcesCreate, owner_id: int) -> Resources | None:
    resource = Resources(
        name=resource.name,
        capacity=resource.capacity,
        owner_id=owner_id
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource

def update_resource(db: Session,resource_id: int,  resource: ResourcesUpdate, current_user: User) -> Resources | None:
    db_resource = db.query(Resources).filter(Resources.id == resource_id).first()
    if not db_resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    if resource.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    if resource.name is not None:
        db_resource.name = resource.name
    if resource.capacity is not None:
        db_resource.capacity = resource.capacity
    db.commit()
    db.refresh(db_resource)
    return db_resource

def delete_resource(db: Session, resource_id: int, current_user: User) -> Resources | None:
    resource = db.query(Resources).filter(Resources.id == resource_id).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    if resource.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    db.delete(resource)
    db.commit()
    return resource

#reservation CRUD

#Check reservation time
def get_reservation_by_resource(db: Session, resource_id: int, start_date: datetime, end_date: datetime) -> Reservation:
    overlapping = db.query(Reservation).filter(
        Reservation.resource_id == resource_id,
        Reservation.start_date < end_date,
        Reservation.end_date > start_date,
    ).first()
    return overlapping is not None

def create_reservation(db: Session, reservation: ResourcesCreate, user_id: int):
    resource = db.query(Resources).filter(Resources.id == reservation.resource_id).first()
    if not resource:
        return None, "Resource not found"

    if reservation.start_date >= reservation.end_date:
        return None, "Start data must be after end data"

    if get_reservation_by_resource(db, reservation.resource_id, reservation.start_date, reservation.end_date):
        return None, "Time slot already booked"

    db_reservation = Reservation(
        user_id=user_id,
        resource_id=reservation.resource_id,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
    )
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation, None

def get_user_reservations(db: Session, user_id: int) -> list[Reservation]:
    return db.query(Reservation).filter(Reservation.user_id == user_id).all()

