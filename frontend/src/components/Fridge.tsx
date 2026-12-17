import { useState } from "react";

import type { Ingredient } from "../types";
import { PhotoButton } from "./PhotoButton";

const ITEMS_PER_SHELF = 3;
const MINIMUM_SHELVES = 3;

type Props = {
  ingredients: Ingredient[];
  isOpen: boolean;
  disabled: boolean;
  onEmpty: () => void;
  onFillRandom: () => void;
  onPhoto: (photo: string) => void;
};

function splitIntoShelves(ingredients: Ingredient[]): Ingredient[][] {
  const count = Math.max(MINIMUM_SHELVES, Math.ceil(ingredients.length / ITEMS_PER_SHELF));
  return Array.from({ length: count }, (_, index) =>
    ingredients.slice(index * ITEMS_PER_SHELF, (index + 1) * ITEMS_PER_SHELF),
  );
}

export function Fridge({ ingredients, isOpen, disabled, onEmpty, onFillRandom, onPhoto }: Props) {
  const [isConfirming, setIsConfirming] = useState(false);
  const isEmpty = ingredients.length === 0;

  function confirmEmpty() {
    setIsConfirming(false);
    onEmpty();
  }

  return (
    <aside className={isOpen ? "fridge" : "fridge fridge-closed"} aria-label="Inventory">
      <h1 className="fridge-badge">ChefGPT</h1>

      <div className="fridge-interior">
        {splitIntoShelves(ingredients).map((shelf, index) => (
          <ul className="shelf" key={index}>
            {shelf.map(({ name, quantity, unit }) => (
              <li className="item" key={`${name}-${quantity}`}>
                <span className={`container container-${unit}`}>
                  <strong>{quantity}</strong> {unit}
                </span>
                <span className="item-name">{name}</span>
              </li>
            ))}
          </ul>
        ))}

        {isEmpty && (
          <div className="fridge-empty">
            <h2>Your fridge is empty</h2>
            <p>Take a photo of what you have, or start with a surprise.</p>
            <PhotoButton
              label="Fridge photo"
              className="button-primary"
              disabled={disabled}
              onPhoto={onPhoto}
            />
            <button className="button button-plain" disabled={disabled} onClick={onFillRandom}>
              Random inventory
            </button>
          </div>
        )}
      </div>

      {!isEmpty && !isConfirming && (
        <button
          className="button button-door"
          disabled={disabled}
          onClick={() => setIsConfirming(true)}
        >
          New inventory
        </button>
      )}
      {!isEmpty && isConfirming && (
        <div className="fridge-confirm">
          <span>Throw everything out?</span>
          <button className="button button-plain" disabled={disabled} onClick={confirmEmpty}>
            Empty fridge
          </button>
          <button className="button button-door" onClick={() => setIsConfirming(false)}>
            Keep it
          </button>
        </div>
      )}
    </aside>
  );
}
