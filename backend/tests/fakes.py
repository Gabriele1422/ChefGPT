import re

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult

PICTURE = "data:image/png;base64,ZGlzaA=="


def answer(text: str = "", tool_calls: list[dict] | None = None) -> AIMessage:
    return AIMessage(
        content=text,
        tool_calls=tool_calls or [],
        usage_metadata={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
    )


def call(name: str, /, **args) -> dict:
    return {"name": name, "args": args, "id": f"call_{name}"}


class FakeChatModel(BaseChatModel):
    answers: list[AIMessage]
    received: list

    @property
    def _llm_type(self) -> str:
        return "fake"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.received.append(messages)
        message = self.answers.pop(0)
        return ChatResult(generations=[ChatGeneration(message=message)])

    def _stream(self, messages, stop=None, run_manager=None, **kwargs):
        self.received.append(messages)
        message = self.answers.pop(0)
        for word in re.findall(r"\S+\s*", message.text):
            yield ChatGenerationChunk(message=AIMessageChunk(content=word))
        yield ChatGenerationChunk(
            message=AIMessageChunk(
                content="",
                tool_calls=message.tool_calls,
                usage_metadata=message.usage_metadata,
            )
        )


class FakeImageService:
    def __init__(self):
        self.fails = False

    async def draw_dish(self, name: str) -> str:
        if self.fails:
            raise RuntimeError("image model unavailable")
        return PICTURE


class FakeTavily:
    async def search(self, query: str, max_results: int) -> dict:
        return {
            "results": [
                {
                    "title": "Rice fritters",
                    "url": "https://example.com/fritters",
                    "content": "Mix and fry.",
                }
            ]
        }
