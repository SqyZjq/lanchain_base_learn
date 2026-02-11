# app.py
import streamlit as st
import os
import logging
from rag_service import query
from knowledge_base import ingest_document, DOCS_PATH
from dotenv import load_dotenv

load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 配置常量
MAX_HISTORY_LENGTH = 50  # 最大历史记录数量

st.set_page_config(page_title="测试平台知识库问答助手", page_icon="📚")
st.title("💻 Lemon测试专属知识库系统")

if "history" not in st.session_state:
    st.session_state["history"] = []

if "uploaded_files" not in st.session_state:
    st.session_state["uploaded_files"] = set()

st.sidebar.header("📂 上传文档更新知识库")
uploaded_files = st.sidebar.file_uploader("上传新文档", type=["pdf", "md", "docx"], accept_multiple_files=True)
if uploaded_files:
    os.makedirs(DOCS_PATH, exist_ok=True)
    for uploaded_file in uploaded_files:
        if uploaded_file.name not in st.session_state["uploaded_files"]:
            save_path = os.path.join(DOCS_PATH, uploaded_file.name)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.sidebar.success(f"已上传：{uploaded_file.name}")
            with st.spinner(f"正在加载并向量化 {uploaded_file.name}，请稍候..."):
                try:
                    ingest_document(save_path)
                    st.sidebar.success(f"{uploaded_file.name} 已增量入库！")
                    st.session_state["uploaded_files"].add(uploaded_file.name)
                except Exception as e:
                    st.sidebar.error(f"{uploaded_file.name} 处理失败: {e}")

# 聊天历史展示
for chat in st.session_state["history"]:
    with st.chat_message("user"):
        st.markdown(chat["query"])
    with st.chat_message("assistant"):
        st.markdown(chat["answer"])
        st.markdown("**内容来源：**")
        for src in chat["sources"]:
            st.markdown(f"- {src}")

# 底部输入框
user_query = st.chat_input("请输入你的问题...")

if user_query:
    # 输入验证
    user_query = user_query.strip()
    if not user_query:
        st.warning("请输入有效的问题")
    else:
        st.chat_message("user").markdown(user_query)
        answer_placeholder = st.empty()
        sources_placeholder = st.empty()
        answer = ""

        try:
            # 查询知识库
            answer_stream, sources = query(user_query, stream=True)
            
            # 流式显示答案
            for chunk in answer_stream:
                if chunk:  # 确保 chunk 不为空
                    answer += chunk
                    answer_placeholder.markdown(answer)
            
            # 显示来源信息
            if sources:
                sources_placeholder.markdown("**内容来源：**")
                for src in sources:
                    sources_placeholder.markdown(f"- {src}")
            else:
                sources_placeholder.markdown("*未找到相关来源*")

            # 保存到历史记录（限制数量）
            st.session_state["history"].append({
                "query": user_query,
                "answer": answer,
                "sources": sources
            })
            
            # 限制历史记录数量
            if len(st.session_state["history"]) > MAX_HISTORY_LENGTH:
                st.session_state["history"] = st.session_state["history"][-MAX_HISTORY_LENGTH:]
            
            logger.info(f"查询完成: {user_query[:50]}...")
        
        except ValueError as e:
            # 输入验证错误
            error_msg = str(e)
            st.error(f"输入错误: {error_msg}")
            logger.warning(f"输入验证失败: {error_msg}")
        
        except Exception as e:
            # 其他错误
            error_msg = f"查询失败: {str(e)}"
            st.error(error_msg)
            logger.error(f"查询失败: {error_msg}", exc_info=True)
            
            # 即使出错也显示错误信息
            answer_placeholder.markdown(f"❌ {error_msg}")
        
        st.rerun()
