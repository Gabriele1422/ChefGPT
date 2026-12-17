import { useState, type KeyboardEvent } from "react";

import { PhotoButton } from "./PhotoButton";

const DEFAULT_PHOTO_MESSAGE = "What food do you see in this photo?";

type Props = {
  models: string[];
  model: string;
  tokens: string;
  disabled: boolean;
  onModelChange: (model: string) => void;
  onSend: (text: string, photo?: string) => void;
};

export function Composer({ models, model, tokens, disabled, onModelChange, onSend }: Props) {
  const [text, setText] = useState("");
  const [photo, setPhoto] = useState<string>();
  const canSend = !disabled && (text.trim() !== "" || photo !== undefined);

  function send() {
    if (!canSend) return;
    onSend(text.trim() || DEFAULT_PHOTO_MESSAGE, photo);
    setText("");
    setPhoto(undefined);
  }

  function handleKeyDown(event: KeyboardEvent) {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      send();
    }
  }

  return (
    <footer className="composer">
      <div className="composer-box">
        {photo && (
          <div className="attachment">
            <img src={photo} alt="Photo to send" />
            <button className="button button-plain" onClick={() => setPhoto(undefined)}>
              Remove photo
            </button>
          </div>
        )}
        <textarea
          rows={1}
          value={text}
          placeholder="Ask for a recipe, or say what you bought"
          aria-label="Message"
          onChange={(event) => setText(event.target.value)}
          onKeyDown={handleKeyDown}
        />
        <div className="composer-actions">
          <PhotoButton
            label="Add photo"
            className="button-plain"
            disabled={disabled}
            onPhoto={setPhoto}
          />
          <select
            value={model}
            aria-label="Model"
            onChange={(event) => onModelChange(event.target.value)}
          >
            {models.map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
          <button className="button button-primary" disabled={!canSend} onClick={send}>
            Send
          </button>
        </div>
      </div>
      <p className="tokens">This chat: {tokens}</p>
    </footer>
  );
}
