from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

prompt = ChatPromptTemplate.from_template('写一首关于{topic}的五言绝句。')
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

# 2. 组装流水线 (这就是 LCEL)
# 数据流：字典 -> 提示词 -> 模型 -> 字符串
chain = prompt | model | parser

# 3. 运行整个链
# 你只需要调用一次 invoke，数据会自动流过所有环节

result = chain.invoke({"topic":"人工智能"})

print(result)