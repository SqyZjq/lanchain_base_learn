import pytest
import requests

# 基础 URL，根据实际环境修改
BASE_URL = "http://localhost:8080"

class TestUserLogin:
    """用户登录接口测试类"""

    def test_normal_login_success(self):
        """
        测试用例1：正常登录场景
        验证：正确的用户名和密码应该返回成功状态码和正确的响应结构
        """
        # 准备测试数据
        url = f"{BASE_URL}/api/user/login"
        payload = {
            "username": "testuser",
            "password": "test123"
        }

        # 发送请求
        response = requests.post(url, json=payload)

        # 断言状态码
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"

        # 断言响应体结构
        response_json = response.json()
        assert "code" in response_json, "响应中缺少code字段"
        assert "message" in response_json, "响应中缺少message字段"
        assert "data" in response_json, "响应中缺少data字段"

        # 断言业务逻辑（假设成功时code为0）
        assert response_json["code"] == 0, f"期望code为0，实际得到{response_json['code']}"
        assert response_json["message"] == "success", f"期望message为'success'，实际得到{response_json['message']}"

        # 断言data字段结构（如果存在token等字段）
        if response_json["data"]:
            assert "token" in response_json["data"], "data中缺少token字段"

    def test_abnormal_login_wrong_password(self):
        """
        测试用例2：异常场景 - 密码错误
        验证：错误的密码应该返回相应的错误码和错误信息
        """
        # 准备测试数据
        url = f"{BASE_URL}/api/user/login"
        payload = {
            "username": "testuser",
            "password": "wrongpassword"
        }

        # 发送请求
        response = requests.post(url, json=payload)

        # 断言状态码（通常业务错误也返回200，但code不为0）
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"

        # 断言响应体结构
        response_json = response.json()
        assert "code" in response_json, "响应中缺少code字段"
        assert "message" in response_json, "响应中缺少message字段"

        # 断言业务逻辑（假设密码错误时code为1001）
        assert response_json["code"] != 0, "密码错误时code不应该为0"
        assert "password" in response_json["message"].lower() or "error" in response_json["message"].lower(), \
            f"错误信息应该包含密码相关提示，实际得到：{response_json['message']}"

    def test_abnormal_login_missing_field(self):
        """
        测试用例3：异常场景 - 缺少必填字段
        验证：缺少username或password字段应该返回相应的错误
        """
        # 测试缺少username字段
        url = f"{BASE_URL}/api/user/login"
        payload_missing_username = {
            "password": "test123"
        }

        response = requests.post(url, json=payload_missing_username)

        # 断言状态码（可能是400 Bad Request）
        assert response.status_code in [400, 200], f"期望状态码400或200，实际得到{response.status_code}"

        # 如果返回200，则检查业务错误码
        if response.status_code == 200:
            response_json = response.json()
            assert response_json["code"] != 0, "缺少必填字段时code不应该为0"
        # 如果返回400，检查响应结构
        elif response.status_code == 400:
            response_json = response.json()
            assert "error" in response_json or "message" in response_json, "400响应中应该包含错误信息"

    def test_boundary_username_length(self):
        """
        测试用例4：边界值测试 - 用户名长度边界
        验证：极长或极短的用户名应该被正确处理
        """
        # 测试极短用户名（空字符串）
        url = f"{BASE_URL}/api/user/login"
        payload_short = {
            "username": "",  # 空字符串
            "password": "test123"
        }

        response = requests.post(url, json=payload_short)

        # 断言状态码
        assert response.status_code in [400, 200], f"期望状态码400或200，实际得到{response.status_code}"

        # 如果返回200，检查业务错误码
        if response.status_code == 200:
            response_json = response.json()
            assert response_json["code"] != 0, "空用户名时code不应该为0"

    def test_boundary_password_length(self):
        """
        测试用例5：边界值测试 - 密码长度边界
        验证：极长或极短的密码应该被正确处理
        """
        # 测试极长密码
        url = f"{BASE_URL}/api/user/login"
        long_password = "a" * 1000  # 1000个字符的密码
        payload_long = {
            "username": "testuser",
            "password": long_password
        }

        response = requests.post(url, json=payload_long)

        # 断言状态码
        assert response.status_code in [200, 400, 413], f"期望状态码200、400或413，实际得到{response.status_code}"

        # 如果返回200，检查响应结构
        if response.status_code == 200:
            response_json = response.json()
            assert "code" in response_json, "响应中缺少code字段"

    def test_sql_injection_prevention(self):
        """
        测试用例6：安全性测试 - SQL注入尝试
        验证：系统应该能够防止SQL注入攻击
        """
        # SQL注入尝试
        url = f"{BASE_URL}/api/user/login"
        payload_sql_injection = {
            "username": "admin' OR '1'='1",
            "password": "anything"
        }

        response = requests.post(url, json=payload_sql_injection)

        # 断言状态码
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"

        # 断言不应该成功登录
        response_json = response.json()
        assert response_json["code"] != 0, "SQL注入尝试不应该成功登录"


if __name__ == "__main__":
    # 可以直接运行此文件进行测试
    pytest.main([__file__, "-v"])