from fastapi import Request, HTTPException, status, Depends
from src.utils.settings import settings
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError
from src.user.models import UserModel
from src.utils.db import get_db
from datetime import datetime, timedelta, timezone

def is_authenticated(request: Request, db: Session=Depends(get_db)):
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
        "remaining_time": remaining_time}