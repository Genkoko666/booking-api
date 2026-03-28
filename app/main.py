from fastapi import FastAPI
from app.database.database import engine, Base
from app.routers import users, resources, reservetion
from app.auth import auth

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(resources.router)
app.include_router(reservetion.router)

@app.get("/")
def root():
    return {"message": "FastApi and SqlAlchemy works!"}




