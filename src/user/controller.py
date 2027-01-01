from fastapi import HTTPException,status,Request,BackgroundTasks
from src.user.dtos import UserSchema, LoginSchema
from sqlalchemy.orm import Session
from src.user.models import UserModel
from pwdlib import PasswordHash
import jwt
from src.utils.settings import settings
from datetime import datetime, timedelta, timezone
from src.utils.mail import send_email

password_hash=PasswordHash.recommended()

def get_password_hash(password):
     return password_hash.hash(password)

def verify_password(plain_password,hashed_password):
     return password_hash.verify(plain_password,hashed_password)

async def register(body:UserSchema, db:Session, bg_task:BackgroundTasks):

    is_user=db.query(UserModel).filter(UserModel.username==body.username).first()
    if is_user:
        raise HTTPException(400, detail="Username already exists")

    is_user=db.query(UserModel).filter(UserModel.email==body.email).first()
    if is_user:
            raise HTTPException(400, detail="Email already exists")

    hash_password=get_password_hash(body.password)

    new_user=UserModel(
         name=body.name, username=body.username, hash_password=hash_password, email=body.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    res = await send_email([new_user.email])
    bg_task.add_task(send_email,[new_user.email])
    print(res)
    
    return new_user

def login_user(body:LoginSchema, db: Session):
    user=db.query(UserModel).filter(UserModel.username==body.username).first()

    if not user:
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username does not exists.")

    if not verify_password(body.password,user.hash_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Password is incorrect.")

    from datetime import datetime, timedelta, timezone

    expiry = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token = jwt.encode(
        {"_id": str(user.id), "exp": expiry},
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    print(expiry)

    return {"token":token}

def is_authenticated(request: Request, db: Session):
    token = request.headers.get("authorization")

    if not token:
        raise HTTPException(status_code=401, detail="Token missing")

    token = token.split(" ")[-1]

    try:
        data = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Login token is expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid login token.")

    user_id = int(data.get("_id"))

    user = db.query(UserModel).filter(UserModel.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized user.")

    exp_time = data.get("exp")
    current_time = datetime.now().timestamp()

    remaining_time = exp_time - current_time

    return {
        "user": user,
        "remaining_time": remaining_time
    }