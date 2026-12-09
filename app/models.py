from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base): #Base 是数据库模型的共同基类
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True) #`id` 唯一标识用户
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False) #`username` 要求唯一
    password_hash: Mapped[str] = mapped_column(String, nullable=False) #`password_hash` 用来保存注册时生成的密码哈希。