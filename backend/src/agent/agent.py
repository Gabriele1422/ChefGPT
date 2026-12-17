import logging

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain.tools import BaseTool
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph.state import CompiledStateGraph

from src.agent.prompt import SYSTEM_PROMPT
from src.core.config import Settings

logger = logging.getLogger(__name__)


@wrap_tool_call
async def return_errors_to_model(request, handler):
    try:
        return await handler(request)
    except Exception as error:
        logger.warning("%s failed: %s", request.tool_call["name"], error)
        return ToolMessage(
            content=f"Error: {error}",
            tool_call_id=request.tool_call["id"],
            status="error",
        )


def build_llm_model(settings: Settings, model: str) -> ChatOpenAI:
    return ChatOpenAI(
        model=model,
        base_url=settings.litellm_base_url,
        api_key=settings.litellm_api_key,
        timeout=100,
        stream_usage=True,
    )


def build_agent(llm: BaseChatModel, tools: list[BaseTool]) -> CompiledStateGraph:
    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        middleware=[return_errors_to_model],
    )
