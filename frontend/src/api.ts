import type { ChatEvent, ChatMessage, ChatRequest, Conversation, Ingredient } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request(path: string, body?: object): Promise<Response> {
  const response = await fetch(API_URL + path, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error(`${path} failed with status ${response.status}`);
  }
  return response;
}

async function requestJson<T>(path: string, body?: object): Promise<T> {
  const response = await request(path, body);
  return response.json();
}

export const getModels = () => requestJson<string[]>("/models");

export const getInventory = () => requestJson<Ingredient[]>("/inventory");

export const resetInventory = (random: boolean) =>
  requestJson<Ingredient[]>("/inventory/reset", { random });

export const getConversations = () => requestJson<Conversation[]>("/history");

export const getConversation = (id: string) => requestJson<ChatMessage[]>(`/history/${id}`);

export async function* streamChat(body: ChatRequest): AsyncGenerator<ChatEvent> {
  const response = await request("/chat/stream", body);
  const reader = response.body!.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) return;

    const lines = (buffer + value).split("\n");
    buffer = lines.pop()!;
    for (const line of lines) {
      if (line) yield JSON.parse(line);
    }
  }
}
