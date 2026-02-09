import tempfile
import os
from prance import ResolvingParser
from openapi_spec_validator import validate_spec
from openapi_spec_validator.exceptions import OpenAPISpecValidatorError
from openapi_spec_validator.readers import read_from_filename

def parse_swagger(swagger_content: str):
    """
    解析 Swagger / OpenAPI 文档，并进行规范校验

    支持：
    - Swagger 2.0
    - OpenAPI 3.x

    Args:
        swagger_content: Swagger/OpenAPI 文档内容（JSON 或 YAML 字符串）

    Returns:
        list: 接口端点信息列表

    Raises:
        ValueError: 文档不合法或解析失败
    """

    # 判断格式
    is_json = swagger_content.strip().startswith("{")
    suffix = ".json" if is_json else ".yaml"

    # 写入临时文件
    with tempfile.NamedTemporaryFile(mode="w", suffix=suffix, delete=False, encoding="utf-8") as f:
        f.write(swagger_content)
        tmp_path = f.name

    try:
        # 使用 prance 解析并解析 $ref
        parser = ResolvingParser(
            tmp_path,
            strict=True
        )
        spec = parser.specification  

        # 使用 openapi-spec-validator 做规范校验（基于文件）
        try:
            spec_for_validate, _ = read_from_filename(tmp_path)
            validate_spec(spec_for_validate)
        except OpenAPISpecValidatorError as e:
            raise ValueError(f"OpenAPI 规范不合法: {e}")

        # 判断 OpenAPI 版本
        openapi_version = spec.get("openapi") or spec.get("swagger")
        if not openapi_version:
            raise ValueError("无法识别 OpenAPI / Swagger 版本")

        is_openapi_v3 = str(openapi_version).startswith("3")

        # 解析接口端点
        parsed_endpoints = []
        paths = spec.get("paths", {})

        for path, path_item in paths.items():
            if not isinstance(path_item, dict):
                continue

            for method, details in path_item.items():
                if method.lower() not in {
                    "get", "post", "put", "delete",
                    "patch", "head", "options", "trace"
                }:
                    continue

                if not isinstance(details, dict):
                    continue

                # Swagger 2.0 / OpenAPI 3.x 请求体处理
                if is_openapi_v3:
                    request_body = details.get("requestBody")
                    parameters = details.get("parameters", [])
                else:
                    request_body = None
                    parameters = details.get("parameters", [])

                endpoint_info = {
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "description": details.get("description", ""),
                    "operationId": details.get("operationId", ""),
                    "parameters": parameters,
                    "requestBody": request_body,
                    "responses": details.get("responses", {})
                }

                parsed_endpoints.append(endpoint_info)

        return parsed_endpoints

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"解析 Swagger 文档失败: {e}")
    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
