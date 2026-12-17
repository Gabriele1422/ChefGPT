import type { ChatMessage, TokenUsage } from "./types";

export function sumTokens(messages: ChatMessage[]): TokenUsage {
  const total = { input: 0, output: 0 };
  for (const event of messages.flatMap((message) => message.events)) {
    if (event.type === "usage") {
      total.input += event.data.input;
      total.output += event.data.output;
    }
  }
  return total;
}

export function formatTokens({ input, output }: TokenUsage): string {
  const [total, sent, received] = [input + output, input, output].map((count) =>
    count.toLocaleString("en"),
  );
  return `${total} tokens (${sent} in, ${received} out)`;
}
