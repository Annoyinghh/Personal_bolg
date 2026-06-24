from langchain_core.prompts import ChatPromptTemplate

# 1. 定义模板：使用 {变量名} 占位
template = ChatPromptTemplate.from_template("请给我讲一个关于 {topic} 的冷笑话。")

# 2. 填充变量 (调用 invoke 方法)

prompt_value = template.invoke({"topic":"程序员"})

print('*'*10)
print("--- 提示词对象 ---")
print(prompt_value)
print('*'*10)
print("\n--- 转化为消息列表 (模型真正看的东西) ---")
print(prompt_value.to_messages())