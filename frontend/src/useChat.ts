import { useState } from "react";

import { getConversation, streamChat } from "./api";
import type { ChatEvent, ChatMessage } from "./types";

const CONNECTION_ERROR = "The answer was interrupted. Check that the backend is running, then try again.";

function addEvent(events: ChatEvent[], event: ChatEvent): ChatEvent[] {
  const last = events.at(-1);
  if (event.type === "text" && last?.type === "text") {
    return [...events.slice(0, -1), { type: "text", data: last.data + event.data }];
  }
  return [...events, event];
}

function addToLastMessage(messages: ChatMessage[], event: ChatEvent): ChatMessage[] {
  const last = messages.at(-1)!;
  return [...messages.slice(0, -1), { ...last, events: addEvent(last.events, event) }];
}

function buildUserMessage(text: string, photo?: string): ChatMessage {
  const events: ChatEvent[] = [{ type: "text", data: text }];
  if (photo) events.unshift({ type: "image", data: photo });
  return { role: "user", events };
}

export function useChat(onInventoryChange: () => void) {
  const [conversationId, setConversationId] = useState<string>(() => crypto.randomUUID());
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isAnswering, setIsAnswering] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  async function send(text: string, model: string, photo?: string) {
    setMessages((current) => [
      ...current,
      buildUserMessage(text, photo),
      { role: "assistant", events: [] },
    ]);
    setIsAnswering(true);

    const receive = (event: ChatEvent) =>
      setMessages((current) => addToLastMessage(current, event));

    try {
      const request = { conversation_id: conversationId, message: text, model, photo };
      for await (const event of streamChat(request)) {
        receive(event);
        if (event.type === "image") onInventoryChange();
      }
    } catch {
      receive({ type: "error", data: CONNECTION_ERROR });
    }

    setIsAnswering(false);
    onInventoryChange();
  }

  function startConversation() {
    setConversationId(crypto.randomUUID());
    setMessages([]);
  }

  async function openConversation(id: string) {
    setIsLoading(true);
    try {
      setMessages(await getConversation(id));
      setConversationId(id);
    } finally {
      setIsLoading(false);
    }
  }

  return {
    conversationId,
    messages,
    isAnswering,
    isLoading,
    send,
    startConversation,
    openConversation,
  };
}
