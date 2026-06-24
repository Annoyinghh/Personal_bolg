# 如何使用生成的测试代码

## 方式1：通过界面操作

1. 生成测试代码后，点击"下载为.py文件"按钮
2. 文件会自动下载为 `test_apis.py`
3. 按照下面的步骤运行

## 方式2：手动保存

1. 点击"复制代码"按钮
2. 创建新文件 `test_apis.py`
3. 粘贴代码并保存

## 运行测试的步骤

### 1. 安装依赖
```bash
pip install pytest requests
```

### 2. 修改配置
打开 `test_apis.py`，找到 `BASE_URL` 变量，修改为你的实际API地址：

```python
BASE_URL = "http://192.168.1.196:8081"  # 改成你的API地址
```

### 3. 运行测试

**基础运行：**
```bash
pytest test_apis.py -v
```

**生成HTML报告：**
```bash
pytest test_apis.py --html=report.html --self-contained-html
```

**只运行特定测试：**
```bash
pytest test_apis.py -k "test_login" -v
```

**显示打印输出：**
```bash
pytest test_apis.py -v -s
```

## 测试结果说明

- ✅ **PASSED** - 测试通过
- ❌ **FAILED** - 测试失败，会显示详细错误信息
- ⚠️ **ERROR** - 测试执行出错（如网络问题、API不可达）

## 常见问题

### 问题1：连接被拒绝
```
requests.exceptions.ConnectionError: Connection refused
```
**解决：** 确保API服务正在运行，BASE_URL配置正确

### 问题2：404错误
```
AssertionError: assert 404 == 200
```
**解决：** 检查API路径是否正确，可能需要添加前缀（如 `/api`）

### 问题3：认证失败
```
AssertionError: assert 401 == 200
```
**解决：** 某些接口需要登录token，需要在代码中添加认证逻辑

## 高级用法

### 添加认证
在 `api_client` fixture中添加token：

```python
@pytest.fixture
def api_client():
    session = requests.Session()
    session.headers.update({
        'Authorization': 'Bearer your_token_here'
    })
    return session
```

### 参数化测试
```python
@pytest.mark.parametrize("user_id", [1, 2, 3])
def test_get_user(api_client, user_id):
    response = api_client.get(f"{BASE_URL}/api/users/{user_id}")
    assert response.status_code == 200
```

### 生成详细报告
```bash
pip install pytest-html
pytest test_apis.py --html=report.html --self-contained-html
```

然后在浏览器打开 `report.html` 查看详细的测试报告。
