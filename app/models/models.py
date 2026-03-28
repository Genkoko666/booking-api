from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    hashed_password = Column(String)

    is_admin = Column(Boolean, default=False)
    resources = relationship("Resources", back_populates="owner")
    reservations = relationship("Reservation", back_populates="user")

class Resources(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    capacity = Column(Integer)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="resources")
    reservations = relationship("Reservation", back_populates="resource")

class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    resource_id = Column(Integer, ForeignKey("resources.id"))
    start_date = Column(DateTime)
    end_date = Column(DateTime)

    user = relationship("User", back_populates="reservations")
    resource = relationship("Resources", back_populates="reservations")