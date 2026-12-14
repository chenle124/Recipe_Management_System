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

## 自动化测试

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

测试使用临时数据库，无需启动 Uvicorn。测试覆盖未提供 JWT 时返回 `401`，以及登录后可以创建菜谱且创建者 ID 正确。