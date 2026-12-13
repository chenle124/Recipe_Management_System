from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import User
from .security import verify_password


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    statement = select(User).where(User.username == username)
    user = db.scalars(statement).one_or_none() #执行查询，找到就得到一个 User 对象，找不到就得到 None

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user