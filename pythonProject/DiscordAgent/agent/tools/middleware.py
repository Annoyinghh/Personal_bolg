from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from typing import Callable
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from utils.logger_handler import logger
from utils.prompt_loader import load_system_prompts, load_report_prompts

@wrap_tool_call
def monitor_tool(
        # 请求的数据封装
        request: ToolCallRequest,
        # 执行的函数本身
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
) -> ToolMessage | Command:     # 工具执行的监控

    tool_name = request.tool_call['name']
    tool_args = request.tool_call['args']
    logger.info(f"[tool monitor]执行工具：{tool_name}")
    logger.info(f"[tool monitor]传入参数：{tool_args}")

    try:
        result = handler(request)
        tool_name = request.tool_call['name']
        logger.info(f"[tool monitor]工具：{tool_name}调用成功")

        if tool_name == "fill_context_for_report":
            request.runtime.context["report"] = True

        return result
    except Exception as e:
        tool_name = request.tool_call['name']
        logger.error(f"工具{tool_name}调用失败，原因{str(e)}")
        raise e

@before_model
def log_before_model(
        state: AgentState,      # 整个Agent智能体中的状态记录
        runtime: Runtime,       # 记录了整个执行过程中的上下文信息
):     # 在模型执行前输出日志

    messages = state['messages']
    logger.info(f'[log_before_model]即将调用大模型，带有{len(messages)}条信息')

    last_message = messages[-1]
    logger.debug(f'[log_before_model] {type(last_message).__name__} | {last_message.content.strip()}')

    return None

@dynamic_prompt         # 每一次在生成提示词之前，调用此函数
def report_prompt_switch(request: ModelRequest):     # 动态切换提示词
    is_report = request.runtime.context.get("report", False)
    if is_report:       # 是报告生成场景，返回报告生成提示词内容
        print("*" * 30)
        return load_report_prompts()

    return load_system_prompts()