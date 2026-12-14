from .database import engine
from .models import Base


def init_db():
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    init_db()
    print("数据库初始化完成")