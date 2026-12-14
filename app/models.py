from sqlalchemy import ForeignKey, JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, JSON, String


class Base(DeclarativeBase):
    pass


class User(Base): #Base 是数据库模型的共同基类
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True) #`id` 唯一标识用户
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False) #`username` 要求唯一
    password_hash: Mapped[str] = mapped_column(String, nullable=False) #`password_hash` 用来保存注册时生成的密码哈希。

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    ingredients: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    steps: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    creator_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False #`ForeignKey("users.id")` 声明 creator_id 引用用户表的主键，`nullable=False` 表示创建者字段必填
    )

    description: Mapped[str | None] = mapped_column(String, nullable=True)
    source: Mapped[str | None] = mapped_column(String, nullable=True)
    url: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)