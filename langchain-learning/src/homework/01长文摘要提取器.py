from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
import os


loader = TextLoader(r"E:\PycharmProjects\langchain-learning\src\homework\data\文本.txt", encoding="utf-8")
docs = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size = 100,
    chunk_overlap = 10
)
split_docs=splitter.split_documents(docs)

promptv1 = ChatPromptTemplate.from_template('请用一句话总结这段话的要点：{text}。')


model = ChatOpenAI(
    # API 密钥
    api_key ="ms-faca77c4-5524-4695-96b7-3ef44e2baae4",

    # API 地址
    base_url="https://api-inference.modelscope.cn/v1",

    # 对应的模型比如 Qwen3-30B
    model = "Qwen/Qwen3-235B-A22B" ,

    temperature=0.7
)

parser = StrOutputParser()

promptv2 = ChatPromptTemplate.from_template('把这段总结转换成“小红书风格（带各种符合内容的表情符号)：{summary}')


summary_chain = promptv1 | model | parser
style_chain = promptv2 | model |parser

# 6. 因为切分成了多块，我们需要遍历处理
# print(f"--- 开始处理，共 {len(split_docs)} 块 ---")

# for i,doc in enumerate(split_docs):
#     #第一步：只运行总结链
#     summary_result = summary_chain.invoke({"text":doc.page_content})
#     # 打印中间结果（还没过第二个提示词的内容
#     print(f"\n--- 块 {i+1} 的原始摘要 ---")
#     print(summary_result)
#     # 第二步：把总结的结果传给第二个链
#     final_result = style_chain.invoke({"summary":summary_result})

#     # 打印最终结果
#     print(f"--- 块 {i+1} 的小红书风格结果 ---")
#     print(final_result)

# 如果没有output 文件夹，就新建一个
output_folder = "output"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 2. 定义输出文件的路径
output_file_path = os.path.join(output_folder, "summary_results.txt")

# 3. 在循环处理时写入文件
# 使用 'w' 模式表示“覆盖写入”，如果想“追加”请用 'a'
with open(output_file_path,"w",encoding="utf-8") as f:
    print(f"--- 开始处理，共 {len(split_docs)} 块 ---")
    
    for i,doc in enumerate (split_docs):
        # 运行 AI 处理
        # 假设你采用了“拆分步骤”的方法
        summary = summary_chain.invoke({"text":doc.page_content})
        final_style = style_chain.invoke({"summary":summary})
        # --- 打印到控制台看进度 ---
        print(f"正在保存第 {i+1} 块...")
        # --- 写入到文件 ---
        f.write(f"==== 第 {i+1} 块内容 ====\n")
        f.write(f"【原始摘要】：\n{summary}\n")
        f.write(f"【小红书风格】：\n{final_style}\n")
        f.write("\n" + "="*30 + "\n\n") 
        # 分割线，方便阅读
print(f"全部处理完成！结果已保存至: {output_file_path}")