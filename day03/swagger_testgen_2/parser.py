"""
Swagger/OpenAPI 文档解析模块
使用 prance 和 openapi-spec-validator 解析和验证 Swagger 文档
"""
import tempfile
import os
from typing import List, Dict, Any
from prance import ResolvingParser
from openapi_spec_validator import validate_spec
from openapi_spec_validator.exceptions import OpenAPISpecValidatorError
from openapi_spec_validator.readers import read_from_filename


def parse_swagger(swagger_content: str) -> List[Dict[str, Any]]:
    """
    解析 Swagger / OpenAPI 文档，并进行规范校验
    
    支持：
    - Swagger 2.0
    - OpenAPI 3.x
    
    Args:
        swagger_content: Swagger/OpenAPI 文档内容（JSON 或 YAML 字符串）
    
    Returns:
        list: 接口端点信息列表，每个元素包含：
            - path: 接口路径
            - method: HTTP 方法
            - summary: 接口描述
            - description: 详细描述
            - operationId: 操作ID
            - parameters: 请求参数列表
            - requestBody: 请求体（OpenAPI 3.x）
            - responses: 响应定义
    
    Raises:
        ValueError: 文档不合法或解析失败
    """
    # 判断格式
    is_json = swagger_content.strip().startswith("{")
    suffix = ".json" if is_json else ".yaml"
    
    # 写入临时文件
    with tempfile.NamedTemporaryFile(
        mode="w", 
        suffix=suffix, 
        delete=False, 
        encoding="utf-8"
    ) as f:
        f.write(swagger_content)
        tmp_path = f.name
    
    try:
        # 使用 prance 解析并解析 $ref
        parser = ResolvingParser(
            tmp_path,
            backend='openapi-spec-validator',
            strict=True
        )
        spec = parser.specification
        
        # 使用 openapi-spec-validator 做规范校验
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
                # 过滤 HTTP 方法
                if method.lower() not in {
                    "get", "post", "put", "delete",
                    "patch", "head", "options", "trace"
                }:
                    continue
                
                if not isinstance(details, dict):
                    continue
                
                # 处理请求体和参数（区分 OpenAPI 2.0 和 3.x）
                if is_openapi_v3:
                    request_body = details.get("requestBody", {})
                    parameters = details.get("parameters", [])
                else:
                    # Swagger 2.0 中，请求体在 parameters 中（in: body）
                    request_body = None
                    parameters = details.get("parameters", [])
                    # 尝试从 parameters 中提取 body 参数
                    for param in parameters:
                        if isinstance(param, dict) and param.get("in") == "body":
                            request_body = param.get("schema", {})
                            break
                
                endpoint_info = {
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "description": details.get("description", ""),
                    "operationId": details.get("operationId", ""),
                    "tags": details.get("tags", []),
                    "parameters": parameters,
                    "requestBody": request_body,
                    "responses": details.get("responses", {}),
                    "security": details.get("security", [])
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


def get_api_info_string(endpoint: Dict[str, Any]) -> str:
    """
    将接口信息格式化为字符串，用于展示
    
    Args:
        endpoint: 接口信息字典
    
    Returns:
        str: 格式化的接口信息字符串
    """
    info_parts = []
    
    if endpoint.get("summary"):
        info_parts.append(f"功能: {endpoint['summary']}")
    
    if endpoint.get("description"):
        info_parts.append(f"描述: {endpoint['description']}")
    
    if endpoint.get("parameters"):
        info_parts.append(f"参数数量: {len(endpoint['parameters'])}")
    
    if endpoint.get("requestBody"):
        info_parts.append("包含请求体: 是")
    
    if endpoint.get("tags"):
        info_parts.append(f"标签: {', '.join(endpoint['tags'])}")
    
    return " | ".join(info_parts) if info_parts else "无额外信息"
