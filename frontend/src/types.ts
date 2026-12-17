export type Unit = "g" | "ml" | "pcs";

export type Ingredient = {
  name: string;
  quantity: number;
  unit: Unit;
};

export type TokenUsage = {
  input: number;
  output: number;
};

export type ChatEvent =
  | { type: "tool" | "image" | "text" | "error"; data: string }
  | { type: "usage"; data: TokenUsage };

export type ChatMessage = {
  role: "user" | "assistant";
  events: ChatEvent[];
};

export type ChatRequest = {
  conversation_id: string;
  message: string;
  model: string;
  photo?: string;
};

export type Conversation = {
  id: string;
  title: string;
};
