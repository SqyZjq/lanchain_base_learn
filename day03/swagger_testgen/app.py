import streamlit as st
from parser import parse_swagger
from generator import generate_test_code

st.set_page_config(page_title="AutoTestGen", layout="wide")
st.title("🧪 AutoTestGen接口测试自动化生成平台")

uploaded_file = st.file_uploader("上传 Swagger JSON 或 YAML 文件", type=["json", "yaml", "yml"])
if uploaded_file:
    content = uploaded_file.read().decode("utf-8")
    st.success("✅ Swagger 文件上传成功，正在解析...")
    try:
        endpoints = parse_swagger(content)
        if not endpoints:
            st.error("❌ 未能解析任何接口，请检查 Swagger 文件内容。")
        else:
            st.success(f"🎉 成功解析 {len(endpoints)} 个接口，请选择一个进行测试代码生成。")  # ✅ 显示接口数量

            selected = st.selectbox("选择一个接口", options=[f"{e['method']} {e['path']}" for e in endpoints])
            if selected:
                endpoint = endpoints[[f"{e['method']} {e['path']}" for e in endpoints].index(selected)]

                if st.button("🎯 生成 Pytest 测试代码"):
                    with st.spinner("正在生成测试脚本..."):
                        code = generate_test_code(endpoint)
                        st.code(code, language="python")
    except Exception as e:
        st.error(f"⚠️ 解析失败：{e}")