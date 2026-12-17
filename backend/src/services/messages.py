from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage

from src.schemas.chat import ChatEvent, ChatMessage, TokenUsage

OLD_PHOTO = {"type": "text", "text": "[photo already analysed]"}


def build_user_message(text: str, photo: str | None) -> HumanMessage:
    content = [{"type": "text", "text": text}]
    if photo:
        content.append({"type": "image_url", "image_url": {"url": photo}})
    return HumanMessage(content=content)


def hide_photos(messages: list[BaseMessage]) -> list[BaseMessage]:
    return [
        hide_photo(message) if isinstance(message, HumanMessage) else message
        for message in messages
    ]


def hide_photo(message: HumanMessage) -> HumanMessage:
    content = [
        OLD_PHOTO if block["type"] == "image_url" else block
        for block in message.content
    ]
    return HumanMessage(content=content)


def count_tokens(messages: list[BaseMessage]) -> TokenUsage:
    usages = [
        message.usage_metadata
        for message in messages
        if isinstance(message, AIMessage) and message.usage_metadata
    ]
    return TokenUsage(
        input=sum(usage["input_tokens"] for usage in usages),
        output=sum(usage["output_tokens"] for usage in usages),
    )


def to_events(message: BaseMessage) -> list[ChatEvent]:
    events = []

    if isinstance(message, HumanMessage):
        events += [
            ChatEvent(type="image", data=block["image_url"]["url"])
            for block in message.content
            if block["type"] == "image_url"
        ]
    if isinstance(message, ToolMessage) and message.artifact:
        events.append(ChatEvent(type="image", data=message.artifact))
    if message.text and not isinstance(message, ToolMessage):
        events.append(ChatEvent(type="text", data=message.text))
    if isinstance(message, AIMessage):
        events += [
            ChatEvent(type="tool", data=call["name"]) for call in message.tool_calls
        ]

    return events


def to_chat_messages(turn: list[BaseMessage]) -> list[ChatMessage]:
    question, *answers = turn
    answer_events = [event for answer in answers for event in to_events(answer)]
    usage = ChatEvent(type="usage", data=count_tokens(answers))

    return [
        ChatMessage(role="user", events=to_events(question)),
        ChatMessage(role="assistant", events=[*answer_events, usage]),
    ]
