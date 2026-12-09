from sqlalchemy import create_engine

DATABASE_URL = "sqlite:///./recipes.db" #DATABASE_URL 指定数据库文件，并且因为从项目根目录运行命令，所以 recipes.db 会创建在项目根目录

engine = create_engine(DATABASE_URL) #`engine` 负责建立数据库连接，等到首次使用连接时才会创建文件