import pytest
import requests

# 配置
BASE_URL = "http://192.168.1.196:8081"
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoiUkVTSURFTlQiLCJ1c2VySWQiOjIzOCwiaWF0IjoxNzczOTk3NTkzLCJleHAiOjE3NzQwODM5OTN9.Z9CBxZZbMT8qHeZ0EZoClycH3qtvpZDAZfaBei9Imv0"

@pytest.fixture
def api_client():
    session = requests.Session()
    if AUTH_TOKEN:
        # 添加认证token到请求头
        session.headers.update({
            'Authorization': f'Bearer {AUTH_TOKEN}' if not AUTH_TOKEN.startswith('Bearer') else AUTH_TOKEN
        })
    return session

@pytest.mark.parametrize("payload, expected_status", [
    # 正常场景
    ({"wish_id": 1}, 200),
    ({"wish_id": 1000000}, 200),
    
    # 边界场景
    ({"wish_id": 0}, 400),
    ({"wish_id": -1}, 400),
    ({"wish_id": 2147483647}, 200),
    
    # 类型异常场景
    ({"wish_id": "abc"}, 400),
    ({"wish_id": 3.14}, 400),
    ({"wish_id": None}, 400),
    ({"wish_id": [1, 2]}, 400),
    ({"wish_id": {"id": 1}}, 400),
    
    # 缺失必要参数
    ({}, 400),
])
def test_wish_like_api(api_client, payload, expected_status):
    url = f"{BASE_URL}/api/wish/like"
    response = api_client.put(url, json=payload)
    assert response.status_code == expected_status, f"Expected status {expected_status}, got {response.status_code}. Response: {response.text}"

if __name__ == "__main__":
    pytest.main(["-v", "test_apis.py"])