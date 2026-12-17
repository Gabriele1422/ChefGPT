import logging
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException

from src.api.dependencies import ChatRequestDep, ChatServiceDep
from src.schemas.chat import ChatEvent, ChatMessage, ConversationSummary

logger = logging.getLogger(__name__)

ERROR_MESSAGE = "The model did not answer. Check the backend log for the reason."

chat_router = APIRouter(tags=["chat"])


@chat_router.get("/models")
def get_models(chat_service: ChatServiceDep) -> list[str]:
    return chat_service.models


@chat_router.get("/history")
def get_chats(chat_service: ChatServiceDep) -> list[ConversationSummary]:
    return chat_service.list_conversations()


@chat_router.get("/history/{conversation_id}")
def get_chat(conversation_id: str, chat_service: ChatServiceDep) -> list[ChatMessage]:
    return chat_service.read_conversation(conversation_id)


@chat_router.post("/chat")
async def chat(request: ChatRequestDep, chat_service: ChatServiceDep) -> ChatMessage:
    try:
        async for _ in chat_service.stream(request):
            pass
    except Exception as error:
        logger.exception("Chat failed")
        raise HTTPException(502, ERROR_MESSAGE) from error
    return chat_service.read_conversation(request.conversation_id)[-1]


@chat_router.post("/chat/stream")
async def stream_chat(
    request: ChatRequestDep, chat_service: ChatServiceDep
) -> AsyncIterator[ChatEvent]:
    try:
        async for event in chat_service.stream(request):
            yield event
    except Exception:
        logger.exception("Chat failed")
        yield ChatEvent(type="error", data=ERROR_MESSAGE)
