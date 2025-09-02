# 📚 智能文档问答系统 v2.0

基于 LangChain 和 OpenAI 的智能文档分析工具，支持 PDF、Word、TXT 格式文件的智能问答。

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)

## ✨ 主要功能

- 📁 **多格式支持**: 支持 PDF、Word(.docx)、TXT 格式文档
- 🧠 **智能问答**: 基于文档内容的 AI 问答系统
- 🔍 **源文档追踪**: 显示答案来源和相关文档片段
- 💬 **对话历史**: 保存和查看历史问答记录
- ⚙️ **高级设置**: 可调节文本分割参数
- 📊 **使用统计**: 实时显示使用情况统计

## 🛠️ 技术栈

- **前端**: Streamlit
- **AI 模型**: OpenAI ChatGPT-4o-mini
- **文本向量化**: HuggingFace Sentence Transformers
- **向量数据库**: Chroma
- **文档处理**: LangChain Community

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- OpenAI API 密钥

### 2. 安装依赖

```bash
# 克隆项目
git clone https://github.com/your-username/document-qa-system.git
cd document-qa-system

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置 API 密钥

创建 `.env` 文件：

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 4. 运行应用

```bash
streamlit run framework_v2.py
```

应用将在 `http://localhost:8501` 启动。

## 📦 依赖包列表

```txt
streamlit
langchain
langchain-community
langchain-openai
langchain-huggingface
langchain-core
chromadb==0.4.15
pypdf2==3.0.1
python-docx==0.8.11
python-dotenv==1.0.0
sentence-transformers
```

## 📖 使用指南

### 基本使用流程

1. **上传文档**: 在左侧边栏选择 PDF、Word 或 TXT 文件
2. **调整设置**: 可选调整高级设置（文本块大小、重叠长度等）
3. **处理文档**: 点击"🚀 处理文档"按钮
4. **开始提问**: 使用预设问题或输入自定义问题
5. **查看结果**: 获得基于文档内容的智能回答

### 高级设置说明

- **文本块大小**: 控制文档分割的颗粒度（500-2000字符）
- **重叠长度**: 文本块之间的重叠部分（50-500字符）
- **检索文档数**: 回答问题时参考的文档片段数量（2-8个）

### 支持的文件格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| PDF | `.pdf` | 支持文本型PDF，不支持纯图片PDF |
| Word | `.docx` | 支持现代Word文档格式 |
| 文本 | `.txt` | 支持纯文本文件 |

## 🎯 功能特色

### 智能问答

- 基于文档内容的精准回答
- 支持中英文问答
- 自动引用源文档片段
- 多轮对话支持

### 用户体验

- 直观的 Web 界面
- 实时处理进度显示
- 错误诊断和建议
- 响应式设计

### 性能优化

- HuggingFace 免费向量化（节省 API 费用）
- 本地向量数据库存储
- 智能文档分割策略

## 🔧 高级配置

### 自定义模型

可以在代码中修改使用的模型：

```python
# 修改 ChatGPT 模型
llm = ChatOpenAI(
    temperature=0.1,
    model="gpt-4o-mini"  # 可改为其他模型
)

# 修改 Embedding 模型
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"  # 可改为其他模型
)
```

### 自定义提示模板

在 `QASystem.create_qa_chain()` 方法中修改 `prompt_template` 变量。

## 🐛 常见问题

### 问题 1: 导入错误
```
ImportError: No module named 'langchain_community'
```
**解决**: 
```bash
pip install langchain-community langchain-openai langchain-huggingface
```

### 问题 2: OpenAI API 错误
```
Error code: 401 - Invalid API key
```
**解决**: 
1. 检查 `.env` 文件中的 API 密钥是否正确
2. 确认 API 密钥有足够的使用额度

### 问题 3: 文档处理失败
```
创建问答系统失败
```
**解决**: 
1. 确保网络连接正常
2. 尝试更小的文档文件
3. 检查文档格式是否支持

### 问题 4: 内存使用过高
**解决**: 
1. 减小文档大小
2. 调低文本块数量
3. 重启应用清理内存

## 📊 性能建议

### 文档处理优化

- **文件大小**: 建议小于 10MB
- **文档质量**: 文本清晰的 PDF 效果更好
- **文本块大小**: 1000字符通常效果最佳

### 问答优化

- **具体问题**: 问题越具体，答案越准确
- **上下文**: 可以进行多轮对话深入探讨
- **语言**: 支持中英文混合问答

## 🚀 部署指南

### 本地部署

```bash
# 直接运行
streamlit run framework_v2.py

# 指定端口
streamlit run framework_v2.py --server.port 8502
```

### Docker 部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "framework_v2.py", "--server.address", "0.0.0.0"]
```

```bash
# 构建镜像
docker build -t document-qa .

# 运行容器
docker run -p 8501:8501 -e OPENAI_API_KEY=your_key document-qa
```

### 云端部署

#### Streamlit Cloud (推荐)
1. 将代码推送到 GitHub
2. 访问 [share.streamlit.io](https://share.streamlit.io)
3. 连接 GitHub 仓库
4. 在 Secrets 中设置 `OPENAI_API_KEY`
5. 部署应用

#### Heroku
```bash
# 创建 Procfile
echo "web: streamlit run framework_v2.py --server.port=\$PORT --server.address=0.0.0.0" > Procfile

# 部署
heroku create your-app-name
heroku config:set OPENAI_API_KEY=your_key
git push heroku main
```

## 🔒 安全考虑

- ✅ API 密钥通过环境变量管理
- ✅ 文件上传大小限制
- ✅ 支持的文件格式验证
- ✅ 临时文件自动清理
- ⚠️ 建议生产环境添加用户认证

## 📈 扩展功能

### 计划中的功能
- [ ] 用户认证系统
- [ ] 多用户文档管理
- [ ] API 接口
- [ ] 批量文档处理
- [ ] 更多文档格式支持
- [ ] 云端向量数据库

### 自定义开发
系统采用模块化设计，易于扩展：

- `DocumentProcessor`: 文档处理逻辑
- `QASystem`: 问答系统核心
- 界面组件: 独立的功能模块

## 💡 使用案例

### 适用场景
- 📚 学术研究文献分析
- 📋 企业文档查询系统
- ⚖️ 法律合同条款检索
- 🏥 医疗病历信息提取
- 📊 技术文档问答助手

### 行业应用
- **教育**: 教材内容问答
- **法律**: 合同条款查询
- **医疗**: 病历信息检索
- **金融**: 报告数据分析
- **技术**: 文档知识库

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

### 开发环境设置

```bash
# 克隆开发版本
git clone https://github.com/your-username/document-qa-system.git
cd document-qa-system

# 安装开发依赖
pip install -r requirements-dev.txt

# 运行测试
pytest tests/

# 代码格式化
black framework_v2.py
flake8 framework_v2.py
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 👥 作者与贡献者

- **主要开发者**: George Williamson
- **技术栈**: LangChain + OpenAI + Streamlit

## 📞 联系方式

- 📧 邮箱: George98076883979@gmail.com
- 🐛 问题报告: [GitHub Issues](https://github.com/your-username/document-qa-system/issues)
- 💬 讨论: [GitHub Discussions](https://github.com/your-username/document-qa-system/discussions)

## 🙏 致谢

感谢以下开源项目：
- [LangChain](https://github.com/hwchase17/langchain)
- [Streamlit](https://github.com/streamlit/streamlit)
- [OpenAI](https://openai.com/)
- [HuggingFace](https://huggingface.co/)
- [Chroma](https://github.com/chroma-core/chroma)

## ⭐ 如果这个项目对你有帮助，请给个 Star ⭐

---

**快速开始**: `git clone` → `pip install -r requirements.txt` → `streamlit run framework_v2.py`