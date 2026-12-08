# 菜谱管理系统

基于 FastAPI 的菜谱管理后端。目前已实现 `GET /health`，用于检查服务是否正常运行。

## 本地运行（Windows PowerShell）

需要 Python 3.12。在项目根目录依次运行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

启动后访问 [健康检查接口](http://127.0.0.1:8000/health)，应看到 `{"status":"ok"}`。