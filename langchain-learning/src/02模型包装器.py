from langchain_openai import ChatOpenAI
# from langchain_community.chat_models import ChatOllama # 如果用本地模型

model = ChatOpenAI(
    # API 密钥
    api_key ="ms-faca77c4-5524-4695-96b7-3ef44e2baae4",

    # API 地址
    base_url="https://api-inference.modelscope.cn/v1",

    # 对应的模型比如 Qwen3-30B
    model = "Qwen/Qwen3-235B-A22B" ,

    temperature=0.7
)


# 测试一下
try:
    response = model.invoke("你好，请问你是谁？")
    print(response.content)
except Exception as e:
    print(f"发生错误：{e}")