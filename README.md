# 菜谱管理系统

基于 FastAPI、SQLAlchemy 和 SQLite 的后端项目。用户可以注册、登录并获取 JWT。创建菜谱需要有效 JWT，保存时会把菜谱关联到当前用户。

## 本地运行

需要 Python 3.12。以下命令在项目根目录的 Windows PowerShell 中执行。

### 1. 创建虚拟环境并安装依赖

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. 配置 JWT 签名密钥

参考 `.env.example`。首次运行时，用下面的命令生成本地 `.env`。如果文件已经存在，命令会保留它。

```powershell
if (-not (Test-Path -LiteralPath '.env')) {
    $jwtSecret = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
    "JWT_SECRET_KEY=$jwtSecret" | Set-Content -LiteralPath '.env' -Encoding ascii
}
```

`.env` 包含本地签名密钥，请勿提交到 Git。

### 3. 初始化数据库并启动服务

```powershell
.\.venv\Scripts\python.exe -m app.init_db
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --env-file .env
```

打开 [健康检查](http://127.0.0.1:8000/health)，预期看到 `{"status":"ok"}`。在 [接口文档](http://127.0.0.1:8000/docs) 中，可以依次注册、登录、授权并创建菜谱。授权时，只粘贴登录响应中 `access_token` 的值。

## 项目结构

| 文件 | 职责 |
|---|---|
| `app/main.py` | 定义 FastAPI 路由，处理用户请求和菜谱的增删改查 |
| `app/schemas.py` | 定义请求校验规则和 API 响应字段 |
| `app/models.py` | 定义 `users` 和 `recipes` 表，以及创建者外键 |
| `app/database.py` | 配置 SQLite 连接和每次请求使用的数据库会话 |
| `app/auth.py` | 校验账号密码，从 JWT 识别当前用户 |
| `app/security.py` | 处理密码哈希，签发和验证 JWT |
| `app/init_db.py` | 为新环境初始化数据库表 |
| `tests/test_recipes.py` | 使用临时数据库运行用户、鉴权和菜谱接口测试 |
| `requirements.txt` | 记录运行和测试所需的依赖版本 |
| `.env.example` | 展示 JWT 签名密钥的配置项 |

## 主要 API

启动服务后打开 [Swagger UI](http://127.0.0.1:8000/docs)。

| 方法与路径 | 用途 | 访问权限 |
|---|---|---|
| `GET /health` | 检查服务和数据库连接 | 公开 |
| `POST /users/register` | 注册账号 | 公开 |
| `POST /users/login` | 登录并获取 JWT | 公开 |
| `GET /users/me` | 查看当前账号信息 | 登录用户 |
| `GET /recipes` | 浏览和搜索菜谱，可传 `q`、`limit`、`offset` | 公开 |
| `GET /recipes/{recipe_id}` | 查看指定菜谱详情 | 公开 |
| `GET /users/me/recipes` | 查看自己发布的菜谱 | 登录用户 |
| `POST /recipes` | 发布菜谱 | 登录用户 |
| `PATCH /recipes/{recipe_id}` | 修改自己菜谱的指定字段 | 菜谱主人 |
| `DELETE /recipes/{recipe_id}` | 删除自己的菜谱 | 菜谱主人 |

调用受保护的接口前，先登录并取出响应里的 `access_token`。在 Swagger 的 **Authorize** 中只粘贴令牌字符串。如果使用其他客户端，发送请求头 `Authorization: Bearer <access_token>`。

例如，`GET /recipes?q=chicken&limit=10&offset=0` 会搜索标题包含 `chicken` 的菜谱，最多返回前 10 条。

## 自动化测试

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

测试使用临时数据库，无需启动 Uvicorn。测试覆盖未提供 JWT 时返回 `401`，以及登录后可以创建菜谱且创建者 ID 正确。