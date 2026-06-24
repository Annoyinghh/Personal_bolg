from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage

# 模拟一个模型返回的对象
mock_ai_message = AIMessage(content="这是 AI 返回的纯文本内容")

parser = StrOutputParser()

# 使用解析器处理
clean_text = parser.invoke(mock_ai_message)

print("--- 解析后的结果 ---")
print(clean_text)