# 商品展示系统

## 端口分配

| 服务 | 端口 | 说明 |
|------|------|------|
| 后端 API | 8001 | FastAPI + MySQL |
| 客户端（展示） | 5175 | Vue3 纯展示 |
| 管理端 | 5176 | Vue3 + 登录验证 |

---

## 一、数据库初始化

```bash
# 方式一：直接执行 SQL 脚本
mysql -u root -p < init.sql

# 方式二：手动创建数据库
# 在 MySQL 命令行执行 init.sql 内容
```

---

## 二、后端启动

```bash
cd D:\projects\product-display\backend

# 1. 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 修改配置 .env（填写 MySQL 密码）
notepad .env

# 4. 初始化数据库并创建管理员
python init_db.py

# 5. 启动后端
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
# 或双击 start.bat
```

访问：http://192.168.0.109:8001/docs 查看 API 文档

---

## 三、客户端启动（展示端）

```bash
cd D:\projects\product-display\client

npm install
npm run dev
```

访问：http://192.168.0.109:5175

---

## 四、管理端启动

```bash
cd D:\projects\product-display\admin

npm install
npm run dev
```

访问：http://192.168.0.109:5176  
默认账号：`admin` / `admin123`（首次登录后请修改密码）

---

## 项目结构

```
product-display/
├── init.sql                  # 数据库初始化 SQL
├── backend/
│   ├── .env                  # 配置文件（填写 DB 密码）
│   ├── requirements.txt
│   ├── main.py               # FastAPI 入口
│   ├── init_db.py            # 初始化管理员账户
│   ├── start.bat             # Windows 启动脚本
│   └── app/
│       ├── core/             # config / database / security
│       ├── models/           # SQLAlchemy 模型
│       ├── routers/          # API 路由
│       ├── schemas/          # Pydantic 模型
│       └── static/images/   # 图片存储目录
├── client/                   # Vue3 展示端（端口 5175）
│   └── src/
│       ├── views/            # Home.vue / ProductDetail.vue
│       ├── utils/request.js  # axios 封装
│       └── router/
└── admin/                    # Vue3 管理端（端口 5176）
    └── src/
        ├── views/            # Login / Layout / Products / Categories
        ├── stores/auth.js    # Pinia 登录状态
        ├── utils/request.js  # axios 封装（含 token）
        └── router/           # 路由守卫

```

---

## 数据库表结构

- `users` — 管理员账户
- `categories` — 商品分类
- `products` — 商品主表（含封面图、可见性、排序）
- `product_images` — 商品多图（关联商品，支持多张）

---

## API 接口

### 公开接口（客户端使用）
- `GET /api/products` — 商品列表（支持分页/关键词/分类过滤）
- `GET /api/products/{id}` — 商品详情
- `GET /api/categories` — 分类列表

### 管理接口（需 Bearer Token）
- `POST /api/auth/login` — 登录获取 token
- `GET /api/products/admin/all` — 管理端商品列表
- `POST /api/products` — 新增商品（multipart/form-data）
- `PUT /api/products/{id}` — 编辑商品
- `DELETE /api/products/{id}` — 删除商品
- `POST /api/products/{id}/images` — 追加商品图片
- `DELETE /api/products/{id}/images/{imgId}` — 删除图片
- `POST/PUT/DELETE /api/categories` — 分类管理
