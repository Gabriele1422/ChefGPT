from collections.abc import AsyncIterator

from langchain_core.messages import AIMessageChunk, BaseMessage
from langgraph.graph.state import CompiledStateGraph

from src.schemas.chat import ChatEvent, ChatMessage, ChatRequest, ConversationSummary
from src.services.messages import (
    build_user_message,
    count_tokens,
    hide_photos,
    to_chat_messages,
    to_events,
)

MAX_AGENT_STEPS = 50

Turn = list[BaseMessage]


class ChatService:
    def __init__(self, agents: dict[str, CompiledStateGraph]):
        self.agents = agents
        self.conversations: dict[str, list[Turn]] = {}

    @property
    def models(self) -> list[str]:
        return list(self.agents)

    def list_conversations(self) -> list[ConversationSummary]:
        return [
            ConversationSummary(id=conversation_id, title=turns[0][0].text)
            for conversation_id, turns in self.conversations.items()
        ]

    def read_conversation(self, conversation_id: str) -> list[ChatMessage]:
        turns = self.conversations.get(conversation_id, [])
        return [message for turn in turns for message in to_chat_messages(turn)]

    async def stream(self, request: ChatRequest) -> AsyncIterator[ChatEvent]:
        turns = self.conversations.get(request.conversation_id, [])
        history = [message for turn in turns for message in turn]
        question = build_user_message(request.message, request.photo)
        answers = []

        agent_stream = self.agents[request.model].astream(
            {"messages": [*hide_photos(history), question]},
            config={"recursion_limit": MAX_AGENT_STEPS},
            stream_mode=["messages", "updates"],
        )

        async for mode, data in agent_stream:
            if mode == "messages":
                chunk, _ = data
                if isinstance(chunk, AIMessageChunk) and chunk.text:
                    yield ChatEvent(type="text", data=chunk.text)
            else:
                for update in data.values():
                    for message in update["messages"]:
                        answers.append(message)
                        for event in to_events(message):
                            if event.type != "text":
                                yield event

        self.conversations[request.conversation_id] = [*turns, [question, *answers]]
        yield ChatEvent(type="usage", data=count_tokens(answers))
