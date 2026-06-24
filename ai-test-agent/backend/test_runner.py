import pytest
import requests
from typing import Dict, Any

class TestRunner:
    """测试执行器"""

    def __init__(self, base_url: str = ""):
        self.base_url = base_url
        self.session = requests.Session()

    def execute_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """执行HTTP请求"""
        full_url = f"{self.base_url}{url}" if self.base_url else url
        return self.session.request(method, full_url, **kwargs)

    def assert_status_code(self, response: requests.Response, expected: int):
        """断言状态码"""
        assert response.status_code == expected, \
            f"Expected {expected}, got {response.status_code}"

    def assert_json_contains(self, response: requests.Response, key: str):
        """断言JSON响应包含指定键"""
        data = response.json()
        assert key in data, f"Key '{key}' not found in response"

    def assert_response_time(self, response: requests.Response, max_ms: int):
        """断言响应时间"""
        elapsed_ms = response.elapsed.total_seconds() * 1000
        assert elapsed_ms < max_ms, \
            f"Response time {elapsed_ms}ms exceeds {max_ms}ms"
