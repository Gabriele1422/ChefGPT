import { useState, type ChangeEvent } from "react";

import { readPhotoAsBase64 } from "../photo";

type Props = {
  label: string;
  className: string;
  disabled: boolean;
  onPhoto: (photo: string) => void;
};

export function PhotoButton({ label, className, disabled, onPhoto }: Props) {
  const [failed, setFailed] = useState(false);

  async function handleChange(event: ChangeEvent<HTMLInputElement>) {
    const input = event.target;
    const file = input.files?.[0];
    if (!file) return;

    try {
      onPhoto(await readPhotoAsBase64(file));
      setFailed(false);
    } catch {
      setFailed(true);
    }
    input.value = "";
  }

  return (
    <label className={`button ${className}`} aria-disabled={disabled}>
      {failed ? "Try a JPG or PNG" : label}
      <input type="file" accept="image/*" disabled={disabled} onChange={handleChange} />
    </label>
  );
}
