from langchain_text_splitters import RecursiveCharacterTextSplitter
# 模拟一段长文本
long_text = """
LangChain 是一个用于开发由语言模型驱动的应用程序的框架。
它使得构建复杂的 LLM 应用变得简单。
这里的文字是为了演示切分功能而特意写的长一点。
我们要确保每一块都不会超过模型处理的上限。
"""
# 定义切分器：每块最多 20 字，重叠 5 字（防止语义断点）
splitter = RecursiveCharacterTextSplitter(
    chunk_size=20, 
    chunk_overlap=5
)

chunks = splitter.split_text(long_text)

print(f'--- 切分成了 {len(chunks)} 块 --')

for i, chunk in enumerate(chunks):
    print(f"块 {i}: {chunk}")