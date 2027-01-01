from fastapi import APIRouter,Depends,status, Request, BackgroundTasks
from sqlalchemy.orm import Session
from src.user.dtos import UserSchema, UserResponseSchema, LoginSchema, AuthResponseSchema
from src.utils.db import get_db
from src.user import controller

user_routes=APIRouter(prefix="/user")

@user_routes.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
async def register(body:UserSchema,bg_task:BackgroundTasks,db:Session=Depends(get_db)):
    return await controller.register(body, db, bg_task)

@user_routes.post("/login", status_code=status.HTTP_200_OK)
def login_user(body:LoginSchema,db:Session=Depends(get_db)):
    return controller.login_user(body,db)

@user_routes.get("/is_auth", status_code=status.HTTP_200_OK,response_model=AuthResponseSchema)
def is_auth(request:Request,db:Session=Depends(get_db)):
    return controller.is_authenticated(request,db)


