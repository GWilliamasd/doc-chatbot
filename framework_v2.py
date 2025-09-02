# 第2天：功能增强与错误处理
# 目标：增加多种文档格式支持、改进用户体验、添加错误处理

import streamlit as st
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import tempfile
import time
from datetime import datetime

# 加载环境变量
load_dotenv()

# 页面配置
st.set_page_config(
    page_title="智能文档问答系统 v2.0",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #4CAF50, #45a049);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .chat-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .question-box {
        background-color: #e3f2fd;
        padding: 0.8rem;
        border-radius: 8px;
        border-left: 4px solid #2196f3;
        margin: 0.5rem 0;
    }
    .answer-box {
        background-color: #f3e5f5;
        padding: 0.8rem;
        border-radius: 8px;
        border-left: 4px solid #9c27b0;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


class DocumentProcessor:
    """文档处理类"""

    def __init__(self):
        self.supported_formats = {
            'pdf': PyPDFLoader,
            'docx': Docx2txtLoader,
            'txt': TextLoader
        }

    def load_document(self, file_path, file_type):
        """根据文件类型加载文档"""
        try:
            loader_class = self.supported_formats.get(file_type.lower())
            if not loader_class:
                raise ValueError(f"不支持的文件格式: {file_type}")

            loader = loader_class(file_path)
            return loader.load()
        except Exception as e:
            raise Exception(f"加载文档失败: {str(e)}")

    def split_documents(self, documents, chunk_size=1000, chunk_overlap=200):
        """分割文档"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        return text_splitter.split_documents(documents)


class QASystem:
    """问答系统类"""

    def __init__(self):
        self.qa_chain = None
        self.vector_store = None

    def create_qa_chain(self, texts):
        """创建问答链"""
        try:
            # 创建嵌入
            embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

            # 创建向量数据库
            self.vector_store = Chroma.from_documents(
                documents=texts,
                embedding=embeddings,
                persist_directory=f"./chroma_db_{int(time.time())}"
            )

            # 自定义提示模板
            prompt_template = """你是一个专业、友好的文档助手。请基于提供的文档内容回答用户问题。

回答规则：
1. 📖 只基于提供的文档内容回答问题
2. 🎯 回答要准确、详细且有条理
3. 📍 如果可以，请指出信息来源或相关段落
4. ❓ 如果文档中没有相关信息，请诚实说明
5. 💡 可以提供额外的相关建议或提问引导

文档内容：
{context}

用户问题：{question}

请提供专业且有帮助的回答："""

            PROMPT = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )

            # 创建问答链
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=ChatOpenAI(
                    temperature=0.1,
                    model="gpt-4o-mini"  # 使用ChatGPT模型
                ),
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 4}  # 增加检索的文档块数量
                ),
                chain_type_kwargs={"prompt": PROMPT},
                return_source_documents=True  # 返回源文档
            )

            return True
        except Exception as e:
            raise Exception(f"创建问答系统失败: {str(e)}")

    def get_answer(self, question):
        """获取答案"""
        if not self.qa_chain:
            raise Exception("问答系统未初始化")

        try:
            response = self.qa_chain({"query": question})
            return response['result'], response.get('source_documents', [])
        except Exception as e:
            raise Exception(f"获取答案失败: {str(e)}")


def main():
    # 头部标题
    st.markdown("""
    <div class="main-header">
        <h1>📚 智能文档问答系统 v2.0</h1>
        <p>支持PDF、Word、TXT格式 | 智能问答 | 源文档追踪</p>
    </div>
    """, unsafe_allow_html=True)

    # 侧边栏
    with st.sidebar:
        st.header("📤 文档上传")

        # 文件上传
        uploaded_file = st.file_uploader(
            "选择文档文件",
            type=['pdf', 'docx', 'txt'],
            help="支持PDF、Word文档、纯文本文件"
        )

        if uploaded_file:
            st.success(f"✅ 已选择: {uploaded_file.name}")

            # 文件信息
            file_size = len(uploaded_file.read()) / 1024  # KB
            uploaded_file.seek(0)  # 重置文件指针
            st.info(f"📊 文件大小: {file_size:.1f} KB")

            # 高级设置
            with st.expander("⚙️ 高级设置"):
                chunk_size = st.slider("文本块大小", 500, 2000, 1000, 100)
                chunk_overlap = st.slider("重叠长度", 50, 500, 200, 50)
                retrieval_k = st.slider("检索文档数", 2, 8, 4, 1)

        # 使用统计
        if 'usage_stats' in st.session_state:
            st.markdown("---")
            st.header("📊 使用统计")
            stats = st.session_state.usage_stats
            st.metric("处理文档数", stats['documents_processed'])
            st.metric("回答问题数", stats['questions_answered'])

    # 主界面
    if uploaded_file is not None:
        col1, col2 = st.columns([1, 4])

        with col1:
            process_btn = st.button("🚀 处理文档", use_container_width=True)

        with col2:
            if 'document_processed' in st.session_state and st.session_state.document_processed:
                st.success("✅ 文档已处理完成，可以开始提问")
            else:
                st.info("点击左侧按钮处理文档")

        if process_btn:
            # 获取高级设置的值（如果没有则使用默认值）
            chunk_size = st.session_state.get('chunk_size', 1000)
            chunk_overlap = st.session_state.get('chunk_overlap', 200)
            process_document(uploaded_file, chunk_size, chunk_overlap)

        # 问答界面
        if 'qa_system' in st.session_state:
            show_qa_interface()

    else:
        # 欢迎页面
        show_welcome_page()


def process_document(uploaded_file, chunk_size=1000, chunk_overlap=200):
    """处理上传的文档"""
    try:
        # 初始化处理器
        processor = DocumentProcessor()
        qa_system = QASystem()

        # 进度条和状态
        progress_container = st.container()
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()

            # 1. 保存文件
            status_text.text('💾 正在保存文件...')
            progress_bar.progress(10)

            file_extension = uploaded_file.name.split('.')[-1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_file_path = tmp_file.name

            # 2. 加载文档
            status_text.text('📖 正在加载文档内容...')
            progress_bar.progress(30)

            documents = processor.load_document(tmp_file_path, file_extension)

            # 3. 分割文本
            status_text.text('✂️ 正在分割文本...')
            progress_bar.progress(50)

            texts = processor.split_documents(documents, chunk_size, chunk_overlap)

            # 4. 创建向量数据库
            status_text.text('🧠 正在创建知识库...')
            progress_bar.progress(70)

            qa_system.create_qa_chain(texts)

            # 5. 完成
            status_text.text('✅ 处理完成！')
            progress_bar.progress(100)

            time.sleep(1)  # 让用户看到完成状态

        # 清理UI
        progress_container.empty()

        # 保存到session state
        st.session_state.qa_system = qa_system
        st.session_state.document_processed = True
        st.session_state.document_info = {
            'name': uploaded_file.name,
            'pages': len(documents),
            'chunks': len(texts),
            'processed_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 更新使用统计
        if 'usage_stats' not in st.session_state:
            st.session_state.usage_stats = {'documents_processed': 0, 'questions_answered': 0}
        st.session_state.usage_stats['documents_processed'] += 1

        # 清理临时文件
        os.unlink(tmp_file_path)

        # 显示处理结果
        st.balloons()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📄 页数", len(documents))
        with col2:
            st.metric("📝 文本块", len(texts))
        with col3:
            st.metric("⏰ 处理时间", "刚刚")

        st.rerun()  # 刷新页面显示问答界面

    except Exception as e:
        st.error(f"❌ 处理失败: {str(e)}")

        # 错误诊断
        with st.expander("🔧 错误诊断"):
            st.write("请检查以下项目：")
            st.write("1. ✅ 网络连接是否正常")
            st.write("2. ✅ OpenAI API密钥是否正确")
            st.write("3. ✅ 文档文件是否完整")
            st.write("4. ✅ 文件格式是否支持")


def show_qa_interface():
    """显示问答界面"""
    st.markdown("---")

    # 文档信息
    if 'document_info' in st.session_state:
        info = st.session_state.document_info
        with st.expander("📋 文档信息"):
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.write(f"📄 **文件名**: {info['name']}")
            with col2:
                st.write(f"📖 **页数**: {info['pages']}")
            with col3:
                st.write(f"📝 **文本块**: {info['chunks']}")
            with col4:
                st.write(f"⏰ **处理时间**: {info['processed_time']}")

    # 问答区域
    st.header("💬 智能问答")

    # 预设问题
    st.subheader("🎯 快速提问")
    col1, col2, col3 = st.columns(3)

    preset_questions = [
        "这个文档的主要内容是什么？",
        "请总结文档的关键要点",
        "文档中提到了哪些重要概念？"
    ]

    for i, (col, question) in enumerate(zip([col1, col2, col3], preset_questions)):
        with col:
            if st.button(f"❓ {question}", key=f"preset_{i}"):
                get_and_display_answer(question)

    # 自定义问题
    st.subheader("✏️ 自定义问题")
    question = st.text_area(
        "请输入您的问题：",
        placeholder="例如：文档中是否提到了具体的实施方案？",
        height=80
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        ask_btn = st.button("🔍 获取答案", use_container_width=True)
    with col2:
        if st.button("🗑️ 清除历史", use_container_width=True):
            if 'chat_history' in st.session_state:
                st.session_state.chat_history = []
                st.success("✅ 历史记录已清除")
                st.rerun()

    if ask_btn and question.strip():
        get_and_display_answer(question)

    # 显示对话历史
    show_chat_history()


def get_and_display_answer(question):
    """获取并显示答案"""
    if 'qa_system' not in st.session_state:
        st.error("❌ 请先处理文档")
        return

    try:
        with st.spinner('🤔 正在思考中...'):
            answer, source_docs = st.session_state.qa_system.get_answer(question)

        # 显示答案
        st.markdown(f'<div class="question-box"><strong>❓ 问题：</strong> {question}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="answer-box"><strong>💡 回答：</strong><br>{answer}</div>', unsafe_allow_html=True)

        # 显示源文档（如果有）
        if source_docs:
            with st.expander("📚 参考来源"):
                for i, doc in enumerate(source_docs[:2], 1):  # 只显示前两个
                    st.write(f"**来源 {i}:**")
                    st.write(doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content)
                    st.markdown("---")

        # 保存到历史
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []

        st.session_state.chat_history.append({
            'question': question,
            'answer': answer,
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'sources': len(source_docs) if source_docs else 0
        })

        # 更新统计
        st.session_state.usage_stats['questions_answered'] += 1

    except Exception as e:
        st.error(f"❌ 获取答案失败: {str(e)}")


def show_chat_history():
    """显示对话历史"""
    if 'chat_history' in st.session_state and st.session_state.chat_history:
        st.markdown("---")
        st.header("📚 对话历史")

        # 倒序显示（最新的在上面）
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            with st.container():
                st.markdown(f"""
                <div class="chat-container">
                    <div class="question-box">
                        <strong>❓ [{chat['timestamp']}] 问题：</strong> {chat['question']}
                    </div>
                    <div class="answer-box">
                        <strong>💡 回答：</strong><br>{chat['answer']}
                        <br><small>📚 参考来源: {chat['sources']} 个文档片段</small>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def show_welcome_page():
    """显示欢迎页面"""
    st.markdown("## 🎯 功能特点")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        ### 📁 多格式支持
        - PDF文档
        - Word文档(.docx)
        - 纯文本文件(.txt)
        """)

    with col2:
        st.markdown("""
        ### 🧠 智能问答
        - 基于文档内容回答
        - 源文档引用追踪
        - 上下文理解
        """)

    with col3:
        st.markdown("""
        ### 🛠️ 高级功能
        - 自定义文本分割
        - 对话历史记录
        - 使用统计分析
        """)

    st.markdown("---")
    st.markdown("## 📝 使用指南")

    steps = [
        "1. 📤 在左侧上传您的文档文件",
        "2. ⚙️ 根据需要调整高级设置",
        "3. 🚀 点击'处理文档'按钮",
        "4. ❓ 使用预设问题或自定义问题",
        "5. 💡 获得基于文档的智能回答"
    ]

    for step in steps:
        st.markdown(f"**{step}**")


if __name__ == "__main__":
    main()