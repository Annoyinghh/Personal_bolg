from langchain.agents import create_agent
from model.factor import chat_model
from agent.tools.discord_tools import (load_discord_data, segment_conversations, 
                                        evaluate_session_validity, summarize_discord_metrics)

from utils.path_tool import get_abs_path

def load_main_prompt():
    prompt_path = get_abs_path("prompts/main_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()

class DiscordAnalyzerAgent:
    def __init__(self):
        self.tools = [load_discord_data, segment_conversations, 
                      evaluate_session_validity, summarize_discord_metrics]
        
        # 使用自定义环境中的 create_agent
        self.agent = create_agent(
            model=chat_model,
            tools=self.tools,
            system_prompt=load_main_prompt()
        )

    def analyze(self, file_path: str, output_file: str = "analysis_report.xlsx"):
        query = f"""
        请分析这个 Discord Excel 日志文件：{file_path}。
        你需要按顺序执行以下任务：
        1. 加载 Excel 数据。
        2. 将数据切分为逻辑会话块。
        3. 对切分出的每一个会话块，分别调用评估工具判断其有效性（你需要逐个索引调用，直到处理完所有会话）。
        4. 最后，汇总所有结果并生成报表，保存到 {output_file}。
        请在最后一步输出完整的分析结果报表。
        """
        
        input_dict = {
            "messages": [
                {"role": "user", "content": query},
            ]
        }
        
        # 使用自定义 agent 的 invoke 或 stream
        # 根据 react_agent.py 的参考，它支持 .stream
        result_content = ""
        try:
            # 尝试使用 invoke 如果支持，或者使用 stream 获取最后的结果
            for chunk in self.agent.stream(input_dict, stream_mode="values"):
                latest_message = chunk["messages"][-1]
                if hasattr(latest_message, 'content'):
                    result_content = latest_message.content
                elif isinstance(latest_message, dict):
                    result_content = latest_message.get('content', '')
            
            return {"output": result_content}
        except Exception as e:
            # 如果 .stream 失败，尝试直接调用或 invoke
            try:
                res = self.agent.invoke(input_dict)
                return {"output": res["messages"][-1].content}
            except:
                raise e

if __name__ == "__main__":
    analyzer = DiscordAnalyzerAgent()
