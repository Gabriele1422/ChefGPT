import Markdown, { type Components } from "react-markdown";
import remarkGfm from "remark-gfm";

import { formatTokens } from "../tokens";
import type { ChatEvent, ChatMessage } from "../types";

const TOOL_LABELS: Record<string, string> = {
  read_inventory: "Looking in the fridge",
  add_ingredient: "Putting food in the fridge",
  update_quantity: "Updating the fridge",
  search_web: "Searching the web",
  cook_recipe: "Cooking the dish",
};

const markdownComponents: Components = {
  a: ({ href, children }) => (
    <a href={href} target="_blank" rel="noreferrer">
      {children}
    </a>
  ),
};

type Props = {
  message: ChatMessage;
  isAnswering: boolean;
};

export function Message({ message, isAnswering }: Props) {
  const { role, events } = message;

  return (
    <article className={`message message-${role}`}>
      {events.map((event, index) => (
        <EventView
          key={index}
          event={event}
          next={events[index + 1]}
          role={role}
          isAnswering={isAnswering}
        />
      ))}
      {isAnswering && events.length === 0 && <p className="tool tool-running">Thinking</p>}
    </article>
  );
}

type EventViewProps = {
  event: ChatEvent;
  next?: ChatEvent;
  role: ChatMessage["role"];
  isAnswering: boolean;
};

function EventView({ event, next, role, isAnswering }: EventViewProps) {
  switch (event.type) {
    case "tool": {
      const isRepeated = next?.type === "tool" && next.data === event.data;
      if (isRepeated) return null;
      const isRunning = isAnswering && !next;
      return (
        <p className={isRunning ? "tool tool-running" : "tool"}>
          {TOOL_LABELS[event.data] ?? event.data}
        </p>
      );
    }
    case "image":
      return (
        <img
          className="picture"
          src={event.data}
          alt={role === "user" ? "Your photo" : "The finished dish"}
        />
      );
    case "text":
      return role === "user" ? (
        <p className="user-text">{event.data}</p>
      ) : (
        <Markdown
          remarkPlugins={[remarkGfm]}
          disallowedElements={["img"]}
          components={markdownComponents}
        >
          {event.data}
        </Markdown>
      );
    case "error":
      return (
        <p className="error" role="alert">
          {event.data}
        </p>
      );
    case "usage":
      return <p className="tokens">{formatTokens(event.data)}</p>;
  }
}
