import pandas as pd
from langchain_core.tools import tool
from utils.excel_handler import read_discord_excel, save_analysis_excel
from model.factor import chat_model
from utils.logger_handler import logger
from datetime import timedelta
import json
import os

# 全局状态存储（用于 Agent 在工具间传递数据，避免复杂的 LangGraph 状态管理）
_internal_state = {
    "raw_df": None,
    "sessions": [],
    "evaluations": [],
    "metrics": {}
}

@tool
def load_discord_data(file_path: str) -> str:
    """读取 Discord 导出的 Excel 文件。输入参数为文件路径。"""
    df = read_discord_excel(file_path)
    if df is not None:
        _internal_state["raw_df"] = df
        return f"成功加载 Excel，包含 {len(df)} 条消息记录。"
    return "加载 Excel 失败，请检查路径和格式。"

@tool
def segment_conversations(time_threshold_minutes: int = 30) -> str:
    """
    将原始消息切分为逻辑会话块。
    切分规则：相邻两条消息时间间隔超过指定分钟数，则视为新会话。
    """
    df = _internal_state.get("raw_df")
    if df is None:
        return "请先调用 load_discord_data 加载数据。"
    
    df = df.sort_values('created_at')
    sessions = []
    current_session = []
    
    last_time = None
    
    for _, row in df.iterrows():
        current_time = row['created_at']
        
        if last_time is not None and (current_time - last_time) > timedelta(minutes=time_threshold_minutes):
            sessions.append(current_session)
            current_session = []
        
        current_session.append(row.to_dict())
        last_time = current_time
    
    if current_session:
        sessions.append(current_session)
    
    _internal_state["sessions"] = sessions
    return f"成功切分出 {len(sessions)} 个独立会话。"

from utils.path_tool import get_abs_path

def load_discord_eval_prompt():
    prompt_path = get_abs_path("prompts/discord_eval_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()

@tool
def evaluate_session_validity(session_index: int) -> str:
    """
    对指定的会话块进行业务有效性评估。
    输入参数为会话的索引（从0开始）。
    """
    sessions = _internal_state.get("sessions")
    if not sessions or session_index >= len(sessions):
        return f"无效的会话索引: {session_index}"
    
    session_data = sessions[session_index]
    content_str = "\n".join([f"{m['author_name']}: {m['content']}" for m in session_data])
    
    base_prompt = load_discord_eval_prompt()
    prompt = f"""
    {base_prompt}

    待分析对话内容：
    {content_str}
    """
    
    try:
        response = chat_model.invoke(prompt)
        # 简单解析 JSON，实际可能需要更健壮的解析
        res_text = response.content.strip()
        if "```json" in res_text:
            res_text = res_text.split("```json")[1].split("```")[0].strip()
        
        eval_result = json.loads(res_text)
        eval_result["session_index"] = session_index
        _internal_state["evaluations"].append(eval_result)
        
        return f"会话 {session_index} 评估完成：{eval_result['status']}"
    except Exception as e:
        logger.error(f"评估会话 {session_index} 出错: {str(e)}")
        return f"评估会话 {session_index} 失败。"

@tool
def summarize_discord_metrics(output_file: str = "analysis_report.xlsx") -> str:
    """
    汇总所有评估结果，计算指标（有效率、平均响应时间等），并生成包含详细信息的最终 Excel 报表。
    """
    sessions = _internal_state.get("sessions")
    evals = _internal_state.get("evaluations")
    
    if not evals:
        return "还没有评估结果，请先调用 evaluate_session_validity。"
    
    # 建立一个以 session_index 为键的字典方便查找
    eval_dict = {e['session_index']: e for e in evals}
    
    detailed_results = []
    valid_count = 0
    total_response_time_sec = 0
    responded_sessions = 0
    
    for i, session in enumerate(sessions):
        eval_info = eval_dict.get(i, {"status": "未评估", "order_id": "无", "reason": "无"})
        
        # 基础数据
        res = {
            "会话索引": i,
            "对话预览": "\n".join([f"{m['author_name']}: {m['content']}" for m in session[:3]]) + ("..." if len(session) > 3 else ""),
            "判定状态": eval_info.get("status"),
            "订单号": eval_info.get("order_id"),
            "判定理由": eval_info.get("reason"),
            "响应时间(秒)": 0
        }
        
        if eval_info.get("status") == "有效":
            valid_count += 1
            # 计算响应时间
            if len(session) >= 2:
                first_msg = session[0]
                first_reply = None
                for msg in session[1:]:
                    if msg['author_name'] != first_msg['author_name']:
                        first_reply = msg
                        break
                
                if first_reply:
                    delta = (first_reply['created_at'] - first_msg['created_at']).total_seconds()
                    res["响应时间(秒)"] = delta
                    total_response_time_sec += delta
                    responded_sessions += 1
        
        detailed_results.append(res)

    total_sessions = len(sessions)
    avg_response_time = total_response_time_sec / responded_sessions if responded_sessions > 0 else 0
    
    report_text = f"""
    === Discord 业务分析报告 ===
    总会话数: {total_sessions}
    有效业务会话: {valid_count} ({valid_count/total_sessions*100:.1f}%)
    平均首次响应时间: {avg_response_time/60:.2f} 分钟
    结果已保存至 Excel 文件。
    ==========================
    """
    
    # 导出详细报表到 Excel
    results_df = pd.DataFrame(detailed_results)
    save_analysis_excel(results_df, output_file)
    
    return report_text
