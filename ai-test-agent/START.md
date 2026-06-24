# 启动说明

## 方式1：两个终端分别启动（推荐）

### 终端1 - 启动后端
```powershell
cd E:\PycharmProjects\ai-test-agent
conda activate ai-test-agent
python backend/main.py
```

### 终端2 - 启动前端
```powershell
cd E:\PycharmProjects\ai-test-agent
conda activate ai-test-agent
python frontend_server.py
```

然后访问：http://localhost:3000

## 方式2：使用conda run

### 终端1
```powershell
cd E:\PycharmProjects\ai-test-agent
conda run -n ai-test-agent python backend/main.py
```

### 终端2
```powershell
cd E:\PycharmProjects\ai-test-agent
conda run -n ai-test-agent python frontend_server.py
```

## 访问地址

- 前端：http://localhost:3000
- 后端API：http://localhost:8002
- 后端文档：http://localhost:8002/docs

## 停止服务

在各自的终端按 `Ctrl+C`
