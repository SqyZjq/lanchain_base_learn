"""
AutoTestGen - 基于 AI 的接口测试代码自动生成工具
Streamlit Web 界面主程序
"""
import streamlit as st
from parser import parse_swagger, get_api_info_string
from generator import generate_test_code

# 页面配置
st.set_page_config(
    page_title="AutoTestGen",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        margin: 1rem 0;
    }
    .code-block {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# 标题
st.markdown('<div class="main-header">🧪 AutoTestGen 接口测试自动化生成平台</div>', unsafe_allow_html=True)

# 侧边栏配置
with st.sidebar:
    st.header("⚙️ 配置")
    base_url = st.text_input(
        "API 基础 URL",
        value="http://localhost:8080",
        help="测试代码中将使用此 URL 作为 API 基础地址"
    )
    
    st.markdown("---")
    st.header("📖 使用说明")
    st.markdown("""
    1. **上传 Swagger 文档**
       - 支持 JSON 和 YAML 格式
       - 支持 Swagger 2.0 和 OpenAPI 3.x
    
    2. **选择接口**
       - 从解析出的接口列表中选择
    
    3. **生成测试代码**
       - 点击生成按钮
       - 复制生成的代码
    """)
    
    st.markdown("---")
    st.markdown("**版本**: 1.0.0")
    st.markdown("**作者**: AutoTestGen Team")

# 主内容区
tab1, tab2 = st.tabs(["📄 文档解析", "📊 接口列表"])

with tab1:
    st.header("上传 Swagger 文档")
    
    # 文件上传
    uploaded_file = st.file_uploader(
        "选择或拖拽 Swagger/OpenAPI 文档文件",
        type=["json", "yaml", "yml"],
        help="支持 JSON 和 YAML 格式的 Swagger/OpenAPI 文档"
    )
    
    if uploaded_file is not None:
        # 读取文件内容
        try:
            content = uploaded_file.read().decode("utf-8")
            st.success(f"✅ 文件上传成功: {uploaded_file.name}")
            
            # 解析 Swagger 文档
            with st.spinner("正在解析 Swagger 文档..."):
                try:
                    endpoints = parse_swagger(content)
                    
                    if not endpoints:
                        st.error("❌ 未能解析任何接口，请检查 Swagger 文件内容。")
                    else:
                        st.success(f"🎉 成功解析 {len(endpoints)} 个接口！")
                        
                        # 保存到 session state
                        st.session_state['endpoints'] = endpoints
                        st.session_state['swagger_content'] = content
                        
                        # 显示解析信息
                        # 判断文档格式
                        if 'openapi' in content.lower():
                            doc_format = 'OpenAPI 3.x'
                        elif 'swagger' in content.lower():
                            doc_format = 'Swagger 2.0'
                        else:
                            doc_format = '未知格式'
                        st.info(f"📋 文档格式: {doc_format}")
                        
                except ValueError as e:
                    st.error(f"⚠️ 解析失败: {e}")
                except Exception as e:
                    st.error(f"❌ 发生错误: {str(e)}")
                    
        except UnicodeDecodeError:
            st.error("❌ 文件编码错误，请确保文件为 UTF-8 编码")
        except Exception as e:
            st.error(f"❌ 读取文件失败: {str(e)}")

with tab2:
    st.header("接口列表与代码生成")
    
    # 检查是否有解析的接口
    if 'endpoints' not in st.session_state or not st.session_state['endpoints']:
        st.warning("⚠️ 请先在上方上传并解析 Swagger 文档")
    else:
        endpoints = st.session_state['endpoints']
        
        # 接口选择
        st.subheader("选择接口")
        
        # 创建接口选择列表（显示更多信息）
        endpoint_options = []
        for i, endpoint in enumerate(endpoints):
            display_text = f"{endpoint['method']} {endpoint['path']}"
            if endpoint.get('summary'):
                display_text += f" - {endpoint['summary']}"
            endpoint_options.append(display_text)
        
        selected_index = st.selectbox(
            "选择一个接口进行测试代码生成",
            options=range(len(endpoints)),
            format_func=lambda x: endpoint_options[x],
            help="选择要生成测试代码的接口"
        )
        
        if selected_index is not None:
            selected_endpoint = endpoints[selected_index]
            
            # 显示接口详情
            st.markdown("---")
            st.subheader("📋 接口详情")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**路径**: `{selected_endpoint['path']}`")
                st.markdown(f"**方法**: `{selected_endpoint['method']}`")
                if selected_endpoint.get('operationId'):
                    st.markdown(f"**操作ID**: `{selected_endpoint['operationId']}`")
            
            with col2:
                if selected_endpoint.get('summary'):
                    st.markdown(f"**功能**: {selected_endpoint['summary']}")
                if selected_endpoint.get('tags'):
                    st.markdown(f"**标签**: {', '.join(selected_endpoint['tags'])}")
            
            # 显示参数信息
            if selected_endpoint.get('parameters'):
                with st.expander("📝 请求参数详情"):
                    st.json(selected_endpoint['parameters'])
            
            # 显示请求体信息
            if selected_endpoint.get('requestBody'):
                with st.expander("📦 请求体详情"):
                    st.json(selected_endpoint['requestBody'])
            
            # 显示响应信息
            if selected_endpoint.get('responses'):
                with st.expander("📤 响应定义"):
                    st.json(selected_endpoint['responses'])
            
            # 生成测试代码
            st.markdown("---")
            st.subheader("🚀 生成测试代码")
            
            if st.button("🎯 生成 Pytest 测试代码", type="primary", use_container_width=True):
                with st.spinner("🤖 AI 正在生成测试代码，请稍候..."):
                    try:
                        code = generate_test_code(selected_endpoint, base_url)
                        
                        # 显示生成的代码
                        st.success("✅ 测试代码生成成功！")
                        st.code(code, language="python", line_numbers=True)
                        
                        # 下载按钮
                        st.download_button(
                            label="📥 下载测试代码",
                            data=code,
                            file_name=f"test_{selected_endpoint['method'].lower()}_{selected_endpoint['path'].replace('/', '_').replace('{', '').replace('}', '')}.py",
                            mime="text/x-python"
                        )
                        
                    except Exception as e:
                        st.error(f"❌ 生成测试代码失败: {str(e)}")
                        st.exception(e)
        
        # 批量操作（可选）
        st.markdown("---")
        with st.expander("📊 所有接口概览"):
            for i, endpoint in enumerate(endpoints):
                st.markdown(f"**{i+1}. {endpoint['method']} {endpoint['path']}**")
                if endpoint.get('summary'):
                    st.caption(endpoint['summary'])
                st.markdown("---")

# 页脚
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "AutoTestGen - 让接口测试更简单 | "
    "Powered by LangChain & DeepSeek"
    "</div>",
    unsafe_allow_html=True
)
