from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import User
from .security import read_access_token_user_id, verify_password

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from .database import get_db


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    statement = select(User).where(User.username == username)
    user = db.scalars(statement).one_or_none() #执行查询，找到就得到一个 User 对象，找不到就得到 None

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail="请登录或重新登录",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        user_id = read_access_token_user_id(credentials.credentials) #验证签名和过期时间，再读取用户 ID
    except (InvalidTokenError, ValueError): #`except` 捕获无效令牌或无法转换成整数的 ID，并返回 401
        raise unauthorized from None

    user = db.get(User, user_id) #按主键查询用户。即使 JWT 有效，如果数据库里已经找不到该用户，也会返回 401
    if user is None:
        raise unauthorized

    return user