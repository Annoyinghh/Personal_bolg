import os
from agent.discord_analyzer_agent import DiscordAnalyzerAgent
import argparse

def main():
    parser = argparse.ArgumentParser(description="Discord 对话分析 Agent")
    parser.add_argument("input", help="输入的 Discord Excel 文件路径")
    parser.add_argument("--output", default="analysis_report.xlsx", help="输出的结果文件路径")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"错误: 找不到输入文件 {args.input}")
        return

    print(f"正在启动 Agent 分析文件: {args.input} ...")
    
    analyzer = DiscordAnalyzerAgent()
    try:
        result = analyzer.analyze(args.input, args.output)
        print("\n" + "="*30)
        print("分析任务完成！")
        print(result["output"])
    except Exception as e:
        print(f"执行过程中出错: {str(e)}")

if __name__ == "__main__":
    main()
