# AutoTestGen - 接口测试代码自动生成工具

## 📖 项目概述

AutoTestGen 是一个基于 AI 的接口测试代码自动生成工具，通过解析 Swagger 文档，使用 LangChain 调用大模型自动生成 Pytest 测试代码，大幅提升接口测试开发效率。

## ✨ 核心功能

### 1. Swagger 文档解析
- ✅ 使用 `prance` 支持 JSON 和 YAML 格式的 Swagger/OpenAPI 文档
- ✅ 使用 `openapi-spec-validator` 验证 OpenAPI 规范是否符合标准
- ✅ 自动提取接口信息：
  - 接口路径（path）
  - HTTP 方法（GET、POST、PUT、DELETE 等）
  - 接口描述（summary）
  - 请求参数（parameters）
  - 请求体（requestBody）
  - 响应定义（responses）

### 2. AI 驱动的测试代码生成
- ✅ 使用 LangChain V1.0+ 调用大模型（DeepSeek）
- ✅ 自动生成符合 Pytest 规范的测试代码
- ✅ 生成的代码包含：
  - 使用 requests 库发送 HTTP 请求
  - 基本断言（状态码、响应体结构验证）
  - 函数式测试组织
  - 完整的可运行代码
  - 必要的注释说明

### 3. 友好的 Web 界面
- ✅ 基于 Streamlit 的简洁 Web 界面
- ✅ 支持文件上传（拖拽或选择）
- ✅ 接口列表展示和选择
- ✅ 实时生成和代码展示
- ✅ 错误提示和状态反馈
- ✅ 代码下载功能

## 🏗️ 架构设计

```
┌─────────────────────────────────────────┐
│         Streamlit Web 界面层            │
│  (文件上传、接口选择、代码展示)          │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│           业务逻辑层                     │
│  ┌─────────────┐  ┌──────────────────┐ │
│  │  parser.py  │  │  generator.py    │ │
│  │ (文档解析)  │  │  (代码生成)      │ │
│  └─────────────┘  └──────────────────┘ │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│           核心框架层                     │
│  ┌─────────────┐  ┌──────────────────┐ │
│  │   prance    │  │    LangChain     │ │
│  │ (文档解析)  │  │   (AI 调用)      │ │
│  └─────────────┘  └──────────────────┘ │
│  ┌──────────────────────────────────┐  │
│  │  openapi-spec-validator          │  │
│  │  (规范验证)                      │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- pip

### 2. 安装依赖

```bash
# 进入项目目录
cd day03/swagger_testgen_2

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入你的 DeepSeek API Key
# 访问 https://platform.deepseek.com/ 获取 API Key
```

`.env` 文件内容示例：
```env
DEEPSEEK_API_KEY=sk-your-api-key-here
```

### 4. 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开，默认地址：`http://localhost:8501`

## 📝 使用说明

### 步骤 1: 上传 Swagger 文档

1. 在 Web 界面中点击"选择或拖拽 Swagger/OpenAPI 文档文件"
2. 选择你的 Swagger JSON 或 YAML 文件
3. 系统会自动解析文档并验证格式

### 步骤 2: 选择接口

1. 在"接口列表"标签页中查看所有解析出的接口
2. 从下拉列表中选择要生成测试代码的接口
3. 可以查看接口的详细信息（参数、请求体、响应等）

### 步骤 3: 生成测试代码

1. 点击"生成 Pytest 测试代码"按钮
2. AI 将自动生成测试代码
3. 可以复制代码或直接下载为 `.py` 文件

## 📁 项目结构

```
swagger_testgen_2/
├── app.py              # Streamlit Web 界面主程序
├── parser.py           # Swagger 文档解析模块
├── generator.py        # AI 测试代码生成模块
├── requirements.txt    # 项目依赖
├── .env.example        # 环境变量模板
└── README.md          # 项目文档
```

## 🔧 模块说明

### parser.py
- `parse_swagger(swagger_content: str)`: 解析 Swagger 文档
- `get_api_info_string(endpoint: dict)`: 格式化接口信息

### generator.py
- `generate_test_code(endpoint_info: dict, base_url: str)`: 生成单个接口的测试代码
- `generate_test_code_batch(endpoints: list, base_url: str)`: 批量生成测试代码

### app.py
- Streamlit Web 应用主程序
- 文件上传、接口选择、代码生成和展示

## 🛠️ 技术栈

- **Web 框架**: Streamlit
- **文档解析**: prance, openapi-spec-validator
- **AI 框架**: LangChain
- **大模型**: DeepSeek
- **测试框架**: Pytest (生成的代码使用)

## 📋 支持的文档格式

- ✅ Swagger 2.0 (JSON/YAML)
- ✅ OpenAPI 3.0 (JSON/YAML)
- ✅ OpenAPI 3.1 (JSON/YAML)
- ✅ 支持 `$ref` 引用解析

## ⚙️ 配置选项

在侧边栏可以配置：
- **API 基础 URL**: 测试代码中将使用此 URL 作为 API 基础地址（默认: `http://localhost:8080`）

## 🐛 常见问题

### 1. 解析失败
- 检查 Swagger 文档格式是否正确
- 确保文档符合 OpenAPI 规范
- 检查文件编码是否为 UTF-8

### 2. 生成代码失败
- 检查 `.env` 文件中的 API Key 是否正确
- 确保网络连接正常（需要访问 DeepSeek API）
- 查看错误提示信息

### 3. 生成的代码无法运行
- 检查 API 基础 URL 是否正确
- 确保安装了 `requests` 和 `pytest` 库
- 根据实际情况修改测试数据

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📞 联系方式

如有问题或建议，请提交 Issue。

---

**AutoTestGen** - 让接口测试更简单 🚀
