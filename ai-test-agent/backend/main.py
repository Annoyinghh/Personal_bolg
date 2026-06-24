from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import requests
from openai import OpenAI

app = FastAPI(title="AI Test Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ModelScope API配置
client = OpenAI(
    api_key="ms-faca77c4-5524-4695-96b7-3ef44e2baae4",
    base_url="https://api-inference.modelscope.cn/v1"
)

class APISpec(BaseModel):
    method: str
    url: str
    description: str
    params: Optional[dict] = None
    body: Optional[dict] = None
    headers: Optional[dict] = None

class TestCaseRequest(BaseModel):
    api_spec: APISpec
    test_framework: str = "pytest"

class ParseAPIDocRequest(BaseModel):
    doc_url: str
    doc_type: str = "auto"

@app.post("/api/generate-testcases")
async def generate_testcases(request: TestCaseRequest):
    """根据接口规范生成测试用例"""
    try:
        prompt = f"""根据以下API接口规范，生成完整的{request.test_framework}测试用例代码：

接口方法: {request.api_spec.method}
接口URL: {request.api_spec.url}
接口描述: {request.api_spec.description}
参数: {request.api_spec.params}
请求体: {request.api_spec.body}
请求头: {request.api_spec.headers}

请生成包含以下场景的测试用例：
1. 正常场景测试
2. 边界值测试
3. 异常场景测试
4. 参数校验测试

要求：
- 在文件开头定义 BASE_URL 和 AUTH_TOKEN 配置变量
- 创建api_client fixture，如果AUTH_TOKEN不为空则添加认证头
- 返回完整可执行的Python测试代码

示例：
```python
import pytest
import requests

BASE_URL = "http://localhost:8080"
AUTH_TOKEN = ""  # 如需认证填写token

@pytest.fixture
def api_client():
    session = requests.Session()
    if AUTH_TOKEN:
        session.headers.update({{'Authorization': f'Bearer {{AUTH_TOKEN}}'}})
    return session
```"""

        response = client.chat.completions.create(
            model="Qwen/Qwen3-235B-A22B",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2000
        )

        test_code = response.choices[0].message.content

        return {
            "success": True,
            "test_code": test_code,
            "framework": request.test_framework
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-flowchart")
async def generate_flowchart(request: TestCaseRequest):
    """生成测试流程图"""
    try:
        prompt = f"""为以下API测试生成Mermaid格式的流程图：

接口: {request.api_spec.method} {request.api_spec.url}
描述: {request.api_spec.description}

生成简洁的测试流程图，包括：
1. 测试准备
2. 请求发送
3. 响应验证
4. 结果判断

只返回Mermaid代码，不要其他说明。"""

        response = client.chat.completions.create(
            model="Qwen/Qwen3-235B-A22B",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1000
        )

        flowchart = response.choices[0].message.content

        return {
            "success": True,
            "flowchart": flowchart
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/parse-api-doc")
async def parse_api_doc(request: ParseAPIDocRequest):
    """解析API文档URL，提取所有接口"""
    try:
        # 尝试获取文档内容
        response = requests.get(request.doc_url, timeout=10)
        response.raise_for_status()
        doc_content = response.text

        # 检测是否是Swagger UI或Knife4j页面，尝试提取真实的API定义URL
        swagger_json_url = None
        if 'swagger-ui' in doc_content.lower() or 'swagger' in request.doc_url.lower() or 'knife4j' in doc_content.lower() or 'doc.html' in request.doc_url.lower():
            import re
            # 尝试从HTML中提取swagger.json或api-docs的URL
            patterns = [
                r'"url"\s*:\s*"([^"]+swagger[^"]*\.json)"',
                r'"url"\s*:\s*"([^"]+api-docs[^"]*)"',
                r'url:\s*"([^"]+swagger[^"]*\.json)"',
                r'url:\s*"([^"]+v[23]/api-docs[^"]*)"',
            ]

            for pattern in patterns:
                match = re.search(pattern, doc_content)
                if match:
                    swagger_json_url = match.group(1)
                    break

            # 如果没找到，尝试常见的路径
            if not swagger_json_url:
                # 从URL中提取基础地址
                from urllib.parse import urlparse
                parsed = urlparse(request.doc_url)
                base_url = f"{parsed.scheme}://{parsed.netloc}"

                common_paths = [
                    '/v2/api-docs',
                    '/v3/api-docs',
                    '/swagger.json',
                    '/api-docs',
                    '/swagger/v2/api-docs',
                    '/v2/api-docs?group=default',
                    '/doc.html/v2/api-docs'
                ]

                for path in common_paths:
                    try:
                        test_url = base_url + path
                        print(f"尝试: {test_url}")
                        test_response = requests.get(test_url, timeout=5)
                        if test_response.status_code == 200:
                            content_type = test_response.headers.get('content-type', '')
                            if 'json' in content_type or test_response.text.strip().startswith('{'):
                                swagger_json_url = test_url
                                print(f"成功找到: {swagger_json_url}")
                                break
                    except Exception as e:
                        print(f"尝试 {test_url} 失败: {e}")
                        continue

        # 如果找到了Swagger JSON URL，重新获取
        if swagger_json_url:
            print(f"找到Swagger JSON: {swagger_json_url}")
            response = requests.get(swagger_json_url, timeout=10)
            response.raise_for_status()
            doc_content = response.text

        # 尝试直接解析Swagger/OpenAPI JSON
        try:
            import json
            swagger_data = json.loads(doc_content)

            if 'paths' in swagger_data:
                # 这是标准的Swagger/OpenAPI格式
                apis = []
                for path, methods in swagger_data['paths'].items():
                    for method, details in methods.items():
                        if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                            apis.append({
                                "method": method.upper(),
                                "url": path,
                                "description": details.get('summary', details.get('description', '无描述')),
                                "params": {},
                                "body": None,
                                "headers": {}
                            })

                return {
                    "success": True,
                    "apis": apis,
                    "count": len(apis)
                }
        except json.JSONDecodeError:
            pass  # 不是JSON格式，继续用AI解析

        # 使用AI解析
        prompt = f"""分析以下API文档内容，提取所有接口信息。

文档内容：
{doc_content[:15000]}

请仔细分析文档，提取所有API接口，以JSON格式返回：
[
  {{
    "method": "GET",
    "url": "/api/users",
    "description": "获取用户列表"
  }},
  {{
    "method": "POST",
    "url": "/api/login",
    "description": "用户登录"
  }}
]

要求：
1. 只返回JSON数组，不要任何其他文字说明
2. 每个接口必须包含method、url、description三个字段
3. 如果是Swagger文档，从paths中提取所有接口
4. method必须是大写（GET、POST、PUT、DELETE等）
5. 确保返回的是有效的JSON格式
6. 如果文档中没有明确的API接口信息，返回空数组[]"""

        llm_response = client.chat.completions.create(
            model="Qwen/Qwen3-235B-A22B",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=6000
        )

        apis_text = llm_response.choices[0].message.content.strip()

        # 清理markdown代码块标记
        if apis_text.startswith("```json"):
            apis_text = apis_text[7:]
        elif apis_text.startswith("```"):
            apis_text = apis_text[3:]
        if apis_text.endswith("```"):
            apis_text = apis_text[:-3]
        apis_text = apis_text.strip()

        print(f"AI返回的文本: {apis_text[:500]}")

        try:
            apis = json.loads(apis_text)
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            import re
            match = re.search(r'\[.*\]', apis_text, re.DOTALL)
            if match:
                apis = json.loads(match.group(0))
            else:
                raise HTTPException(status_code=500, detail=f"无法解析AI返回的JSON。提示：如果是Swagger UI页面，请提供swagger.json或api-docs的URL")

        if not isinstance(apis, list):
            raise HTTPException(status_code=500, detail="返回的不是数组格式")

        # 验证每个API对象的格式
        valid_apis = []
        for api in apis:
            if isinstance(api, dict) and 'method' in api and 'url' in api and 'description' in api:
                valid_apis.append({
                    "method": api['method'].upper(),
                    "url": api['url'],
                    "description": api['description'],
                    "params": api.get('params', {}),
                    "body": api.get('body'),
                    "headers": api.get('headers', {})
                })

        return {
            "success": True,
            "apis": valid_apis,
            "count": len(valid_apis)
        }
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch API doc: {str(e)}")
    except Exception as e:
        import traceback
        print(f"错误: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/batch-generate-testcases")
async def batch_generate_testcases(apis: List[APISpec], test_framework: str = "pytest"):
    """批量生成多个接口的测试用例"""
    try:
        print(f"开始生成 {len(apis)} 个接口的测试用例...")

        # 限制一次最多处理20个接口
        if len(apis) > 20:
            raise HTTPException(status_code=400, detail="一次最多处理20个接口，请分批生成")

        apis_info = "\n\n".join([
            f"接口{i+1}: {api.method} {api.url}\n描述: {api.description}"
            for i, api in enumerate(apis)
        ])

        prompt = f"""为以下 {len(apis)} 个API接口生成完整的{test_framework}测试套件：

{apis_info}

要求：
1. 生成一个完整的测试文件，包含必要的import语句
2. 在文件开头定义配置变量：
   - BASE_URL = "http://localhost:8080"  # API基础地址
   - AUTH_TOKEN = ""  # 认证token，如果接口需要登录则填写
3. 创建api_client fixture，如果AUTH_TOKEN不为空则自动添加到请求头
4. 包含所有接口的测试用例
5. 每个接口包含：正常场景、边界值、异常场景测试
6. 使用pytest fixtures管理测试数据
7. 代码结构清晰，易于维护，可以直接运行
8. 直接返回Python代码，不要markdown格式

示例结构：
```python
import pytest
import requests

# 配置
BASE_URL = "http://localhost:8080"
AUTH_TOKEN = ""  # 如需认证，填写token: "Bearer xxx" 或 "xxx"

@pytest.fixture
def api_client():
    session = requests.Session()
    if AUTH_TOKEN:
        # 根据实际情况选择认证方式
        session.headers.update({{'Authorization': f'Bearer {{AUTH_TOKEN}}'}} if not AUTH_TOKEN.startswith('Bearer') else {{'Authorization': AUTH_TOKEN}})
    return session

def test_xxx(api_client):
    response = api_client.get(f"{{BASE_URL}}/api/xxx")
    assert response.status_code == 200
```

返回完整可执行的Python测试代码。"""

        print("正在调用AI模型...")
        response = client.chat.completions.create(
            model="Qwen/Qwen3-235B-A22B",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=4000
        )

        test_code = response.choices[0].message.content

        # 清理markdown代码块
        if test_code.startswith("```python"):
            test_code = test_code[9:]
        elif test_code.startswith("```"):
            test_code = test_code[3:]
        if test_code.endswith("```"):
            test_code = test_code[:-3]
        test_code = test_code.strip()

        print(f"生成完成，代码长度: {len(test_code)} 字符")

        return {
            "success": True,
            "test_code": test_code,
            "framework": test_framework,
            "api_count": len(apis)
        }
    except Exception as e:
        import traceback
        print(f"生成失败: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5555)
