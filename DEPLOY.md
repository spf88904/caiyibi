# 采易比部署说明（阶段 3）

目标：把本地可跑的 **固定表头 Excel 比价闭环** 放到公网 URL，让陌生人也能注册、上传、比价、导出。本阶段不上 OCR/LLM、不上对象存储/Redis/队列/Alembic。

## 环境变量

### 后端

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `DATABASE_URL` | 是 | 托管 PostgreSQL 连接串，例如 `postgresql://user:pass@host:5432/caiyibi` |
| `SECRET_KEY` | 是 | JWT 签名密钥，线上用足够长的随机串 |
| `PORT` | 否 | 监听端口，默认 `8000`（Render/Railway 会注入） |
| `FRONTEND_ORIGIN` | 线上建议 | CORS 允许来源，逗号分隔，如 `https://xxx.pages.dev,https://xxx.vercel.app` |
| `UPLOAD_DIR` | 否 | 上传目录，默认容器内 `/app/uploads` 或本地 `backend/uploads` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 否 | 默认 `10080`（7 天） |

启动时 `create_all` 会自动建表（users / quotes / quote_items / comparison_sessions / feedback），无需单独迁移。

### 前端（构建时）

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | 线上是 | 公网后端根地址，无尾斜杠，如 `https://caiyibi-api.onrender.com` |

本地未设置时默认 `http://localhost:8000`。

## 启动命令

### 本地（模拟线上）

```bat
cd backend
set DATABASE_URL=postgresql://postgres:你的密码@127.0.0.1:5432/caiyibi
set SECRET_KEY=local-dev-secret
set FRONTEND_ORIGIN=http://localhost:5173,http://127.0.0.1:5173
set UPLOAD_DIR=uploads
set PORT=8000
.venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port %PORT%
```

```bat
cd frontend
set VITE_API_BASE_URL=http://localhost:8000
npm run dev:h5
```

生产构建：

```bat
cd frontend
set VITE_API_BASE_URL=https://你的后端域名
npm run build:h5
```

产物一般在 `frontend/dist/`（已 gitignore）。

### Docker（后端）

在 `backend/` 目录：

```bat
docker build -t caiyibi-api .
docker run --rm -p 8000:8000 ^
  -e PORT=8000 ^
  -e DATABASE_URL=postgresql://... ^
  -e SECRET_KEY=... ^
  -e FRONTEND_ORIGIN=https://你的前端域名 ^
  -e UPLOAD_DIR=/app/uploads ^
  -v caiyibi_uploads:/app/uploads ^
  caiyibi-api
```

等价命令：`uvicorn app.main:app --host 0.0.0.0 --port $PORT`。

## 推荐托管组合

1. **PostgreSQL**：Render PostgreSQL / Neon / Supabase 免费层 → 复制 `DATABASE_URL`。
2. **后端**：Render 或 Railway  
   - Root：`backend`  
   - 构建：`pip install -r requirements.txt`  
   - 启动：`uvicorn app.main:app --host 0.0.0.0 --port $PORT`  
   - 或直接用本仓库 `backend/Dockerfile`。
3. **前端 H5**：Cloudflare Pages 或 Vercel  
   - Root：`frontend`  
   - 构建：`npm ci && npm run build:h5`  
   - 输出目录：`dist`（以实际产物为准）  
   - 环境变量：`VITE_API_BASE_URL=https://你的后端`

## 务必注意的坑

- **CORS**：前端域名必须写进后端 `FRONTEND_ORIGIN`，否则浏览器会拦跨域。
- **上传磁盘**：免费层本地盘常常是临时的，重启会丢 `uploads` 里的原文件；阶段 3 演示可接受。若平台提供持久卷，把 `UPLOAD_DIR` 挂到卷上，并在此文档记录。
- **不要**把本机 `5432` 暴露到公网；始终用托管库。
- 导出的 xlsx、`backend/uploads/`、`backend/.env` 不得进 git。

## 上线冒烟清单

换一台没有本地环境的设备（手机浏览器也可）：

1. 打开公网前端 → 注册  
2. 上传 `test-data/supplier_a_螺丝.xlsx`、`supplier_b_螺丝.xlsx`  
3. 改一个单价保存，刷新仍在  
4. 勾选两份比价，确认有效单价与缺交期高亮  
5. 导出 Excel 打开检查  
6. 重新登录，历史比价可回看  
7. 首页提交一条反馈  

全部通过后，把公网 URL 与测试说明写回 README 顶部。

## 阶段边界

- 不上对象存储 / Redis / 队列 / Alembic。  
- 不做国内 ICP 备案（先海外 URL）。  
- 不加 OCR/LLM；继续固定表头 Excel。
