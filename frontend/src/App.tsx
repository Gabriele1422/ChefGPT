import { useEffect, useState } from "react";

import { getConversations, getInventory, getModels, resetInventory } from "./api";
import { Composer } from "./components/Composer";
import { Fridge } from "./components/Fridge";
import { Message } from "./components/Message";
import { formatTokens, sumTokens } from "./tokens";
import type { Conversation, Ingredient } from "./types";
import { useChat } from "./useChat";

const FRIDGE_PHOTO_MESSAGE = "Here is a photo of my fridge.";
const SUGGESTIONS = ["What should I cook tonight?", "I bought 6 eggs"];

export function App() {
  const [models, setModels] = useState<string[]>([]);
  const [model, setModel] = useState("");
  const [ingredients, setIngredients] = useState<Ingredient[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [isFridgeOpen, setIsFridgeOpen] = useState(true);
  const [isOffline, setIsOffline] = useState(false);
  const chat = useChat(refresh);

  const isBusy = chat.isAnswering || chat.isLoading || model === "";
  const isSaved = conversations.some(({ id }) => id === chat.conversationId);

  async function runRequest(action: () => Promise<void>) {
    try {
      await action();
      setIsOffline(false);
    } catch {
      setIsOffline(true);
    }
  }

  function refresh() {
    return runRequest(async () => {
      setIngredients(await getInventory());
      setConversations(await getConversations());
    });
  }

  function loadModels() {
    return runRequest(async () => {
      const available = await getModels();
      setModels(available);
      setModel(available[0]);
    });
  }

  function reset(random: boolean) {
    return runRequest(async () => setIngredients(await resetInventory(random)));
  }

  function connect() {
    loadModels();
    refresh();
  }

  function send(text: string, photo?: string) {
    setIsFridgeOpen(false);
    chat.send(text, model, photo);
  }

  useEffect(connect, []);

  return (
    <div className="app">
      <Fridge
        ingredients={ingredients}
        isOpen={isFridgeOpen}
        disabled={isBusy}
        onEmpty={() => reset(false)}
        onFillRandom={() => reset(true)}
        onPhoto={(photo) => send(FRIDGE_PHOTO_MESSAGE, photo)}
      />

      <main className="chat">
        <header className="chat-header">
          <button
            className="button button-plain fridge-toggle"
            aria-expanded={isFridgeOpen}
            onClick={() => setIsFridgeOpen(!isFridgeOpen)}
          >
            {isFridgeOpen ? "Close fridge" : "Open fridge"}
          </button>
          <select
            aria-label="Chats"
            value={chat.conversationId}
            disabled={isBusy}
            onChange={(event) => runRequest(() => chat.openConversation(event.target.value))}
          >
            {!isSaved && <option value={chat.conversationId}>New chat</option>}
            {conversations.map(({ id, title }) => (
              <option key={id} value={id}>
                {title}
              </option>
            ))}
          </select>
          <button
            className="button button-plain"
            disabled={isBusy || chat.messages.length === 0}
            onClick={chat.startConversation}
          >
            New chat
          </button>
        </header>

        {isOffline && (
          <p className="error offline" role="alert">
            The backend is not reachable. Start it with “task run” in the backend folder.
            <button className="button button-plain" onClick={connect}>
              Try again
            </button>
          </p>
        )}

        <div className="messages">
          <div className="messages-column">
            {chat.isLoading && (
              <div className="spinner" role="status" aria-label="Loading chat" />
            )}
            {!chat.isLoading && chat.messages.length === 0 && (
              <section className="welcome">
                <h2>Tell me what you have and I’ll cook something with it.</h2>
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    className="button button-plain"
                    key={suggestion}
                    disabled={isBusy}
                    onClick={() => send(suggestion)}
                  >
                    {suggestion}
                  </button>
                ))}
              </section>
            )}
            {!chat.isLoading &&
              chat.messages.map((message, index) => (
                <Message
                  key={index}
                  message={message}
                  isAnswering={chat.isAnswering && index === chat.messages.length - 1}
                />
              ))}
          </div>
        </div>

        <Composer
          models={models}
          model={model}
          tokens={formatTokens(sumTokens(chat.messages))}
          disabled={isBusy}
          onModelChange={setModel}
          onSend={send}
        />
      </main>
    </div>
  );
}
