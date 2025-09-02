import os
from dotenv import load_dotenv
from typing import Optional
import streamlit as st

load_dotenv()

class Settings:
    """应用配置类"""
    
    # 应用基本信息
    APP_NAME: str = os.getenv("APP_NAME", "智能文档问答系统 v2.0")
    APP_VERSION: str = os.getenv("APP_VERSION", "2.0.0")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # OpenAI配置
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # 使用您代码中的模型
    
    # HuggingFace配置
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # 文档处理配置
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    
    # 向量数据库配置
    VECTOR_DB_PATH: str = os.getenv("VECTOR_DB_PATH", "./data/chroma_db")
    
    # Streamlit配置
    STREAMLIT_SERVER_PORT: int = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS: str = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    
    @classmethod
    def validate_config(cls) -> bool:
        """验证配置"""
        if not cls.OPENAI_API_KEY:
            st.error("❌ 未设置 OpenAI API 密钥")
            return False
        return True
    
    @classmethod
    def get_supported_formats(cls) -> dict:
        """获取支持的文件格式"""
        return {
            'pdf': 'PDF文档',
            'docx': 'Word文档',
            'txt': '纯文本文件'
        }

settings = Settings()