# AI Test Agent 使用指南

## 安装步骤

1. **安装Python依赖**
```bash
pip install -r requirements.txt
```

2. **配置API密钥**
```bash
# 复制环境变量模板
copy .env.example .env

# 编辑.env文件，填入你的Anthropic API密钥
ANTHROPIC_API_KEY=your_actual_api_key
```

3. **启动项目**
```bash
# Windows用户直接双击
start.bat

# 或手动启动
python backend/main.py
# 然后在浏览器打开 frontend/index.html
```

## 功能说明

### 1. 自动生成测试用例
- 输入接口的基本信息（方法、URL、描述）
- AI自动生成包含多种场景的测试代码
- 支持pytest和unittest框架

### 2. 生成测试流程图
- 自动生成Mermaid格式的流程图
- 清晰展示测试流程
- 简洁不花哨

### 3. 测试框架支持
- pytest（推荐）
- unittest
- 可扩展其他框架

## 示例

### 示例1：用户登录接口测试

**输入：**
- 方法：POST
- URL：/api/auth/login
- 描述：用户登录接口，接收用户名和密码，返回token

**输出：**
AI会生成包含以下场景的测试用例：
- 正常登录
- 用户名错误
- 密码错误
- 参数缺失
- 空值测试

### 示例2：获取用户列表接口

**输入：**
- 方法：GET
- URL：/api/users
- 描述：获取用户列表，支持分页参数page和size

**输出：**
- 正常获取列表
- 分页参数测试
- 边界值测试
- 权限验证

## 技术架构

```
ai-test-agent/
├── backend/           # FastAPI后端
│   ├── main.py       # 主应用
│   └── test_runner.py # 测试执行器
├── frontend/          # 前端界面
│   └── index.html    # 单页应用
├── requirements.txt   # Python依赖
└── start.bat         # 启动脚本
```

## API接口

### POST /api/generate-testcases
生成测试用例

**请求体：**
```json
{
  "api_spec": {
    "method": "GET",
    "url": "/api/users",
    "description": "获取用户列表"
  },
  "test_framework": "pytest"
}
```

### POST /api/generate-flowchart
生成测试流程图

**请求体：**
```json
{
  "api_spec": {
    "method": "POST",
    "url": "/api/login",
    "description": "用户登录"
  }
}
```

## 注意事项

1. 需要有效的Anthropic API密钥
2. 确保8000端口未被占用
3. 生成的测试代码需要根据实际情况调整
4. 建议在生成后review测试用例

## 后续扩展

- [ ] 支持更多测试框架
- [ ] 测试用例执行功能
- [ ] 测试报告生成
- [ ] 批量接口导入
- [ ] 测试数据管理
- [ ] CI/CD集成
