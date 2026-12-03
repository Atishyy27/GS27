"use client";

import { useEffect, useState } from "react";
import { clearKey, getKey, setKey } from "@/lib/paper/byok";

/** The student's own Gemini key for reading paper photos. Stored in this browser's localStorage only. */
export default function AiKeySection() {
  const [saved, setSaved] = useState(false);
  const [value, setValue] = useState("");
  const [msg, setMsg] = useState("");

  // localStorage exists only in the browser, so read it after mount
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => setSaved(Boolean(getKey())), []);

  function save() {
    if (value.trim().length < 20) return setMsg("That does not look like a full key.");
    setKey(value);
    setValue("");
    setSaved(true);
    setMsg("Saved in this browser.");
  }

  function clear() {
    clearKey();
    setSaved(false);
    setMsg("Removed from this browser.");
  }

  return (
    <section id="ai-key" className="mt-8 rounded-2xl border border-white/10 bg-card p-5">
      <h2 className="font-bold">Your AI key (optional)</h2>
      <p className="mt-2 text-sm text-dim">
        With your own free Google Gemini key, photos of papers are read much better than by the free OCR. The key stays in this
        browser and goes only to Google, never to GS27.{" "}
        <a href="https://aistudio.google.com/app/apikey" target="_blank" rel="noopener noreferrer" className="text-accent hover:underline">Get a key from Google AI Studio</a>
      </p>
      <p className="mt-3 text-sm">{saved ? <span className="text-good">A key is saved in this browser.</span> : <span className="text-faint">No key saved.</span>}</p>
      <div className="mt-3 flex flex-col gap-2 sm:flex-row">
        <input type="password" autoComplete="off" value={value} onChange={(e) => setValue(e.target.value)} placeholder="Paste your Gemini API key"
          aria-label="Gemini API key" className="w-full min-w-0 flex-1 rounded-xl border border-white/15 bg-bg px-3 py-2 text-sm text-fg" />
        <div className="flex gap-2">
          <button type="button" onClick={save} className="rounded-xl bg-accent px-4 py-2 text-sm font-bold text-bg">Save</button>
          {saved && <button type="button" onClick={clear} className="rounded-xl border border-white/20 px-4 py-2 text-sm hover:border-accent hover:text-accent">Clear</button>}
        </div>
      </div>
      {msg && <p className="mt-2 text-xs text-dim">{msg}</p>}
    </section>
  );
}
