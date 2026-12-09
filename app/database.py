from sqlalchemy import create_engine, event

from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./recipes.db" #DATABASE_URL 指定数据库文件，并且因为从项目根目录运行命令，所以 recipes.db 会创建在项目根目录

engine = create_engine(DATABASE_URL) #`engine` 负责建立数据库连接，等到首次使用连接时才会创建文件


@event.listens_for(engine, "connect") #SQLite 的外键检查需要对每个连接开启。该代码会在 SQLAlchemy 建立连接时启用检查，确保菜谱的 creator_id 引用真实存在的用户。
def enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()

SessionLocal = sessionmaker(bind=engine) #`SessionLocal()` 则创建一个会话。后续每个需要访问数据库的请求都会使用自己的会话，在请求结束后关闭它。


def get_db():
    with SessionLocal() as session:
        yield session