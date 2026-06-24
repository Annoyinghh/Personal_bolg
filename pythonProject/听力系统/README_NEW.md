# 听力练习系统 v2.0

一个功能强大的听力练习平台，支持多种练习模式、用户管理、学习统计和社交功能。

## 🎯 功能特性

### 核心功能
- **听力练习**：听音频学单词，支持速度调节（0.5x-2x）
- **听写模式**：听音频输入单词，检验拼写能力
- **选择题模式**：听音频选择正确翻译
- **错题复习**：基于艾宾浩斯遗忘曲线的智能复习

### 用户系统
- 用户注册/登录（JWT认证）
- 个人资料管理
- 等级经验系统
- 成就徽章系统

### 学习管理
- 词库管理（创建、导入、分享）
- 按难度分级（初级/中级/高级）
- 按主题分类（日常/商务/学术等）
- 学习进度追踪

### 数据分析
- 学习统计概览
- 周/月学习趋势图表
- 薄弱单词分析
- 学习热力图
- 学习报告导出

### 社交功能
- 学习小组
- 小组排行榜
- 讨论区
- 全站排行榜

## 🛠 技术栈

### 后端
- **框架**：FastAPI
- **数据库**：SQLite / PostgreSQL
- **ORM**：SQLAlchemy
- **认证**：JWT (python-jose)
- **音频**：gTTS, pydub

### 前端
- **框架**：Vue 3 + Composition API
- **UI库**：Element Plus
- **状态管理**：Pinia
- **图表**：ECharts
- **音频**：Howler.js + Web Speech API
- **构建**：Vite

## 📁 项目结构

```
听力系统/
├── backend/                 # 后端项目
│   ├── app/
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic模式
│   │   ├── routers/        # API路由
│   │   ├── services/       # 业务服务
│   │   ├── config.py       # 配置
│   │   ├── database.py     # 数据库
│   │   └── main.py         # 入口
│   └── requirements.txt
│
├── frontend/               # 前端项目
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   ├── layouts/       # 布局组件
│   │   ├── stores/        # 状态管理
│   │   ├── router/        # 路由配置
│   │   ├── api/           # API封装
│   │   └── styles/        # 样式文件
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## 🚀 快速开始

### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端API文档：http://localhost:8000/docs

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 生产构建
npm run build
```

前端访问：http://localhost:3000

## 📡 API 接口

### 认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户
- `PUT /api/auth/me` - 更新用户信息

### 单词管理
- `GET /api/words` - 获取单词列表
- `POST /api/words` - 创建单词
- `POST /api/words/batch` - 批量创建
- `POST /api/words/import` - 导入JSON
- `GET /api/words/books` - 获取词书列表
- `POST /api/words/books` - 创建词书
- `GET /api/words/books/{id}/words` - 获取词书单词

### 练习
- `POST /api/practice/session/start` - 开始会话
- `POST /api/practice/session/{id}/end` - 结束会话
- `GET /api/practice/words` - 获取练习单词
- `POST /api/practice/submit` - 提交答案
- `GET /api/practice/wrong-words` - 获取错题
- `GET /api/practice/review` - 获取复习单词

### 统计
- `GET /api/stats/overview` - 学习概览
- `GET /api/stats/leaderboard` - 排行榜
- `GET /api/stats/heatmap` - 热力图数据
- `GET /api/stats/report` - 学习报告

### 小组
- `GET /api/groups` - 获取小组列表
- `POST /api/groups` - 创建小组
- `POST /api/groups/{id}/join` - 加入小组
- `POST /api/groups/{id}/leave` - 退出小组
- `GET /api/groups/{id}/members` - 获取成员
- `GET /api/groups/{id}/messages` - 获取消息
- `POST /api/groups/{id}/messages` - 发送消息

## ⚙️ 配置说明

### 环境变量

创建 `.env` 文件：

```env
# 数据库
DATABASE_URL=sqlite:///./listening.db

# JWT
SECRET_KEY=your-secret-key-change-in-production

# 百度翻译API
BAIDU_APP_ID=your_app_id
BAIDU_SECRET_KEY=your_secret_key

# Redis (可选)
REDIS_URL=redis://localhost:6379/0
```

## 📱 功能截图

### 首页
- 快速开始练习
- 学习概览统计
- 热门词库推荐

### 练习模式
- 听力练习：播放音频，显示单词和翻译
- 听写模式：听音频输入单词
- 选择题：听音频选择正确答案

### 统计分析
- 学习数据概览
- 周/月趋势图表
- 薄弱单词列表
- 分类统计饼图

### 社交功能
- 学习小组
- 小组排行榜
- 讨论区

## 🔧 开发指南

### 添加新的练习模式

1. 在 `backend/app/models/progress.py` 添加模式枚举
2. 在 `backend/app/routers/practice.py` 添加处理逻辑
3. 在 `frontend/src/views/` 创建新的练习页面
4. 在 `frontend/src/router/index.js` 添加路由

### 添加新的统计维度

1. 在 `backend/app/routers/stats.py` 添加统计接口
2. 在 `frontend/src/views/Stats.vue` 添加图表展示

## 📝 更新日志

### v2.0.0
- 全新架构：FastAPI + Vue 3
- 新增听写模式和选择题模式
- 新增用户系统和等级系统
- 新增学习小组功能
- 新增排行榜功能
- 新增学习统计和数据分析
- 新增艾宾浩斯遗忘曲线复习

### v1.0.0
- 基础听力练习功能
- JSON词库管理
- 百度翻译集成

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**最后更新**：2024年12月
