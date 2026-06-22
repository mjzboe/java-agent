#!/usr/bin/env python
"""
Java面试题RAG系统 - Streamlit Web界面
"""
import streamlit as st
import os
import sys
from pathlib import Path
import json

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.pipeline import Pipeline, max_nst_o3m_config
from src.prompts import AnswerWithRAGContextStringPrompt
from src.questions_processing import QuestionsProcessor

# 设置页面配置
st.set_page_config(
    page_title="Java面试题RAG系统",
    page_icon="📚",
    layout="wide"
)

# 初始化session state
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = None
    st.session_state.processed = False

def init_pipeline():
    """初始化Pipeline"""
    if st.session_state.pipeline is None:
        try:
            # 使用测试数据集
            test_data_path = Path("data/test_markdown")
            if not test_data_path.exists():
                test_data_path = Path("data/test_set")

            with st.spinner("正在初始化系统..."):
                st.session_state.pipeline = Pipeline(test_data_path, run_config=max_nst_o3m_config)
                st.success("✅ 系统初始化成功！")
        except Exception as e:
            st.error(f"❌ 系统初始化失败: {str(e)}")

def process_documents():
    """处理文档"""
    if st.session_state.pipeline is None:
        st.error("请先初始化系统！")
        return

    with st.spinner("正在处理文档..."):
        try:
            # 解析文档
            st.session_state.pipeline.parse_markdown_reports_sequential()
            st.session_state.chunked = False
            st.session_state.vectorized = False
            st.success("✅ 文档解析完成！")
        except Exception as e:
            st.error(f"❌ 文档解析失败: {str(e)}")

def chunk_documents():
    """分块文档"""
    if st.session_state.pipeline is None:
        st.error("请先初始化系统！")
        return

    with st.spinner("正在分块文档..."):
        try:
            st.session_state.pipeline.chunk_reports()
            st.session_state.chunked = True
            st.session_state.vectorized = False
            st.success("✅ 文档分块完成！")
        except Exception as e:
            st.error(f"❌ 文档分块失败: {str(e)}")

def create_vector_db():
    """创建向量数据库"""
    if st.session_state.pipeline is None:
        st.error("请先初始化系统！")
        return

    if not st.session_state.get('chunked', False):
        st.error("请先分块文档！")
        return

    with st.spinner("正在创建向量数据库..."):
        try:
            st.session_state.pipeline.create_vector_dbs()
            st.session_state.vectorized = True
            st.success("✅ 向量数据库创建完成！")
        except Exception as e:
            st.error(f"❌ 向量数据库创建失败: {str(e)}")

def get_answer(question):
    """获取答案"""
    if st.session_state.pipeline is None:
        return None, "请先初始化系统！"

    if not st.session_state.get('vectorized', False):
        return None, "请先创建向量数据库！"

    try:
        processor = QuestionsProcessor(
            vector_db_dir=st.session_state.pipeline.paths.vector_db_dir,
            documents_dir=st.session_state.pipeline.paths.documents_dir,
            questions_file_path=None,
            new_challenge_pipeline=False
        )

        answer = processor.get_answer_for_topic(
            topic_name="Java基础",
            question=question,
            schema=AnswerWithRAGContextStringPrompt.system_prompt
        )

        return answer, None
    except Exception as e:
        return None, f"获取答案失败: {str(e)}"

# 主界面
st.title("📚 Java面试题RAG系统")
st.markdown("---")

# 侧边栏 - 系统控制
with st.sidebar:
    st.header("系统控制")

    # 初始化按钮
    if st.button("初始化系统", type="primary"):
        init_pipeline()

    st.markdown("---")

    # 文档处理步骤
    st.subheader("文档处理")

    if st.button("1. 解析文档"):
        process_documents()

    if st.button("2. 分块文档"):
        if st.session_state.pipeline is not None:
            chunk_documents()
        else:
            st.error("请先初始化系统！")

    if st.button("3. 创建向量库"):
        if st.session_state.pipeline is not None:
            create_vector_db()
        else:
            st.error("请先初始化系统！")

    st.markdown("---")

    # 系统状态
    st.subheader("系统状态")
    status_text = "未初始化"
    if st.session_state.pipeline is not None:
        if st.session_state.get('vectorized', False):
            status_text = "🟢 就绪"
        elif st.session_state.get('chunked', False):
            status_text = "🟡 已分块"
        elif st.session_state.get('processed', False):
            status_text = "🔴 已解析"
        else:
            status_text = "⚪ 未处理"

    st.write(f"状态: {status_text}")

# 主内容区
if st.session_state.pipeline is not None:
    # 问题输入区域
    st.header("🔍 Java面试题查询")

    # 示例问题
    sample_questions = [
        "Java中ArrayList和LinkedList的区别是什么？",
        "HashMap的工作原理是什么？",
        "volatile关键字的作用是什么？",
        "Java 8有哪些新特性？",
        "ConcurrentHashMap的实现原理是什么？"
    ]

    # 使用expander来显示示例问题
    with st.expander("💡 查看示例问题", expanded=False):
        for i, q in enumerate(sample_questions):
            if st.button(q, key=f"sample_{i}"):
                st.session_state.question_input = q

    # 问题输入框
    question = st.text_input(
        "请输入您的Java面试题：",
        placeholder="例如：Java中ArrayList和LinkedList的区别是什么？",
        value=st.session_state.get('question_input', '')
    )

    # 提交按钮
    if st.button("获取答案", type="primary"):
        if question:
            with st.spinner("正在检索和生成答案..."):
                answer, error = get_answer(question)

                if error:
                    st.error(error)
                else:
                    # 显示答案
                    st.success("✅ 答案生成成功！")

                    # 分步骤显示答案
                    st.subheader("📝 详细分析")

                    # 步骤分析
                    with st.expander("🔬 分步分析", expanded=True):
                        st.markdown(answer.get('step_by_step_analysis', '无'))

                    # 推理总结
                    with st.expander("🧠 推理总结"):
                        st.markdown(answer.get('reasoning_summary', '无'))

                    # 参考页面
                    with st.expander("📚 参考页面"):
                        pages = answer.get('relevant_pages', [])
                        st.write(f"参考了 {len(pages)} 个页面：")
                        for page in pages:
                            st.write(f"- 第 {page} 页")

                    # 最终答案
                    st.subheader("💡 最终答案")
                    st.markdown(f"**{answer.get('final_answer', '无')}**")
        else:
            st.warning("请输入问题！")
else:
    st.info("👈 请在侧边栏点击"初始化系统"开始使用")

# 页脚
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    <p>Java面试题RAG系统 | 基于检索增强生成技术的智能问答</p>
    <p>支持：问题解析、文档检索、答案生成</p>
    </div>
    """,
    unsafe_allow_html=True
)