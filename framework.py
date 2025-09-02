import streamlit as st
import os
from dotenv import load_dotenv
# 修复：移除不需要的导入
from langchain_community.document_loaders import PyPDFLoader  # 修复：使用新的导入路径
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma  # 修复：使用新的导入路径
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import tempfile
load_dotenv()

# 设置页面设置
st.set_page_config(
    page_title="智能文档问答系统",
    page_icon="📚",
    layout="wide",
)

def main():
    st.title("📚 智能文档问答系统")
    st.write("上传PDF文档，我来回答问题")

    # 侧边栏用于上传文件
    with st.sidebar:
        st.header("📤 上传文档")
        uploaded_file = st.file_uploader(
            "选择PDF文件",
            type="pdf",
            help="目前只支持PDF文档"
        )
    # 主界面
    if uploaded_file is not None:
        # 显示文件信息
        st.success(f"✅ 已上传文件: {uploaded_file.name}")
        # 处理文档按钮
        if st.button("🚀 处理文档"):
            process_document(uploaded_file)
    else:
        st.info("👈 请先在左侧上传PDF文件")

        # 显示使用说明
        with st.expander("📖 使用说明"):
            st.write("""
            1. 在左侧上传PDF文档
            2. 点击"处理文档"按钮
            3. 等待文档处理完成
            4. 在问题框中输入你的问题
            5. 获得基于文档内容的智能回答
            """)

def process_document(uploaded_file):
    """处理上传的PDF文档"""
    try:
        # 显示处理进度
        progress_bar = st.progress(0)
        status_text = st.empty()

        # 1. 保存上传的文件到临时目录
        status_text.text("正在保存文件...")
        progress_bar.progress(10)

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_file_path = tmp_file.name

        # 2. 加载PDF文档
        status_text.text('正在加载PDF文档...')
        progress_bar.progress(30)
        loader = PyPDFLoader(tmp_file_path)
        documents = loader.load()
        st.info(f"📄 文档加载完成，共 {len(documents)} 页")

        # 3. 分割文本
        status_text.text('正在分割文本...')
        progress_bar.progress(50)
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        texts = text_splitter.split_documents(documents)
        st.info(f"📝 文本分割完成，共 {len(texts)} 个文本块")

        # 4. 创建向量数据库
        status_text.text("正在创建向量数据库...")
        progress_bar.progress(70)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vector_store = Chroma.from_documents(
            documents=texts,
            embedding=embeddings,
            persist_directory="./chroma_db") # 持久化存储

        # 5. 创建问答链
        status_text.text("正在设置问答系统...")
        progress_bar.progress(90)

        # 自定义提示模板
        prompt_template = """你是一个专业的文档助手。请基于提供的文档内容回答问题。

    规则：
    1. 只使用提供的文档内容回答问题
    2. 如果文档中没有相关信息，请明确说明"根据提供的文档，我找不到相关信息"
    3. 回答要准确、简洁且有帮助
    4. 可以引用具体的内容来支持你的回答

    文档内容: {context}

    问题: {question}

    请提供详细且准确的回答："""

        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"],
        )
        qa_chain = RetrievalQA.from_chain_type(
            llm=ChatOpenAI(
                temperature=0,
                model="gpt-4o-mini"  # 明确指定模型
            ),
            chain_type="stuff",
            retriever=vector_store.as_retriever(
                search_kwargs={"k": 3}
            ),
            chain_type_kwargs={"prompt": prompt}
        )

        # 6. 完成处理
        progress_bar.progress(100)
        status_text.text('✅ 文档处理完成！')

        # 清理临时文件
        os.unlink(tmp_file_path)

        # 将qa_chain存储到session state中
        st.session_state.qa_chain = qa_chain
        st.session_state.document_processed = True
        st.success("🎉 文档处理成功！现在你可以开始提问了。")

        # 显示问答界面
        show_qa_interface()
    except Exception as e:
        st.error(f"❌ 处理文档时出错: {str(e)}")
        st.write("请检查：")
        st.write("1. OpenAI API密钥是否正确设置")
        st.write("2. PDF文件是否损坏")
        st.write("3. 网络连接是否正常")


def show_qa_interface():
    """显示问答界面"""
    st.markdown("---")
    st.header("💬 开始提问")

    # 问题输入
    question = st.text_input(
        "请输入你的问题：",
        placeholder="例如：这个文档的主要内容是什么？"
    )

    if st.button("🔍 获取答案") and question:
        if hasattr(st.session_state, 'qa_chain'):
            with st.spinner('正在思考中...'):
                try :
                    # 获取答案
                    response = st.session_state.qa_chain.run(question)

                    # 显示答案
                    st.markdown("### 📝 回答:")
                    st.write(response)

                    # 保存到历史记录
                    if 'chat_history' not in st.session_state:
                        st.session_state.chat_history = []

                    st.session_state.chat_history.append({
                        'question': question,
                        'answer': response
                    })

                except Exception as e:
                    st.error(f"❌ 获取答案时出错: {str(e)}")
        else:
            st.warning("⚠️ 请先处理文档")

    # 显示历史记录
    if hasattr(st.session_state, 'chat_history') and st.session_state.chat_history:
        with st.expander("📚 对话历史"):
            for i, chat in enumerate(reversed(st.session_state.chat_history)):
                st.markdown(f"**问题 {len(st.session_state.chat_history) - i}:** {chat['question']}")
                st.markdown(f"**回答:** {chat['answer']}")
                st.markdown("---")


# 检查session state中是否有已处理的文档
if hasattr(st.session_state, 'document_processed') and st.session_state.document_processed:
    show_qa_interface()

if __name__ == "__main__":
    main()