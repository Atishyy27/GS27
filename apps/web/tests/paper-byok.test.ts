import { afterEach, describe, expect, it, vi } from "vitest";
import { GEMINI_ENDPOINT, KEY_STORAGE, clearKey, getKey, parseDraft, setKey, transcribe } from "@/lib/paper/byok";

// No network: fetch is mocked in every test. The key below is a dummy string, never a real key.
const KEY = "test-key-not-real";
const IMG = new Blob([new Uint8Array([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3])], { type: "image/jpeg" });
const GOOD = {
  header: { code: "ME46327", exam: "End Sem Examination", year: 2025 },
  questions: [
    { q_no: 1, part: "a", is_or: false, marks: 14, text: "Find a least-square solution of $Ax=b$." },
    { q_no: 1, part: "b", is_or: true, marks: 14, text: "Construct SVD." },
  ],
};

function reply(status: number, body: unknown) {
  return vi.fn<(url: string, init?: RequestInit) => Promise<Response>>(async () => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }));
}
const geminiBody = (obj: unknown) => ({ candidates: [{ content: { parts: [{ text: JSON.stringify(obj) }] }, finishReason: "STOP" }] });

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("transcribe (gemini)", () => {
  it("posts to Google's generateContent with the key only in the header, images inline, schema present", async () => {
    const fetchMock = reply(200, geminiBody(GOOD));
    vi.stubGlobal("fetch", fetchMock);
    const draft = await transcribe("gemini", KEY, [IMG, IMG]);

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe(GEMINI_ENDPOINT);
    expect(new URL(url).hostname).toBe("generativelanguage.googleapis.com");
    expect(url).toMatch(/\/v1beta\/models\/gemini-[\w.-]+:generateContent$/);
    expect(url).not.toContain(KEY);
    expect(init?.method).toBe("POST");
    expect((init?.headers as Record<string, string>)["x-goog-api-key"]).toBe(KEY);
    const body = JSON.parse(init?.body as string);
    expect(JSON.stringify(body)).not.toContain(KEY);
    const inline = body.contents[0].parts.filter((p: { inlineData?: unknown }) => p.inlineData);
    expect(inline).toHaveLength(2);
    expect(inline[0].inlineData).toEqual({ mimeType: "image/jpeg", data: Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3]).toString("base64") });
    expect(body.generationConfig.responseMimeType).toBe("application/json");
    expect(body.generationConfig.responseJsonSchema.properties.questions.items.required).toEqual(["q_no", "part", "is_or", "marks", "text"]);

    expect(draft).toEqual({ ...GOOD, source: "byok", needsCleanup: false });
  });

  it("throws on a malformed reply", async () => {
    vi.stubGlobal("fetch", reply(200, geminiBody({ header: GOOD.header, questions: [{ q_no: 9, part: "z", text: "" }] })));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/not a usable paper/);
    vi.stubGlobal("fetch", reply(200, { candidates: [{ content: { parts: [{ text: "not json {" }] } }] }));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/not valid JSON/);
    vi.stubGlobal("fetch", reply(200, { candidates: [] }));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/no text/);
  });

  it("gives a readable message on 429, 401/403 and 400", async () => {
    vi.stubGlobal("fetch", reply(429, { error: { code: 429, message: "Resource has been exhausted", status: "RESOURCE_EXHAUSTED" } }));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/rate limit.*\(429\).*Wait a minute/);
    vi.stubGlobal("fetch", reply(403, { error: { message: "API key not valid" } }));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/did not accept your API key \(403\)/);
    vi.stubGlobal("fetch", reply(401, {}));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/did not accept your API key \(401\)/);
    vi.stubGlobal("fetch", reply(400, { error: { message: "bad" } }));
    await expect(transcribe("gemini", KEY, [IMG])).rejects.toThrow(/\(400\)/);
  });

  it("refuses to call without a key or images", async () => {
    const fetchMock = reply(200, geminiBody(GOOD));
    vi.stubGlobal("fetch", fetchMock);
    await expect(transcribe("gemini", "  ", [IMG])).rejects.toThrow(/No Gemini API key/);
    await expect(transcribe("gemini", KEY, [])).rejects.toThrow(/No pages/);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe("parseDraft", () => {
  it("accepts null marks/header fields and trims text", () => {
    const d = parseDraft({ header: { code: null, exam: null, year: null }, questions: [{ q_no: 2, part: "a", is_or: false, marks: null, text: " x " }] });
    expect(d.questions[0]).toEqual({ q_no: 2, part: "a", is_or: false, marks: null, text: "x" });
  });
});

describe("key helpers (localStorage gs27:byok:gemini)", () => {
  it("set, get, clear", () => {
    const store = new Map<string, string>();
    vi.stubGlobal("window", {
      localStorage: {
        getItem: (k: string) => store.get(k) ?? null,
        setItem: (k: string, v: string) => void store.set(k, v),
        removeItem: (k: string) => void store.delete(k),
      },
    });
    expect(getKey()).toBeNull();
    setKey("  abc  ");
    expect(store.get(KEY_STORAGE)).toBe("abc");
    expect(getKey()).toBe("abc");
    clearKey();
    expect(getKey()).toBeNull();
  });
  it("is a no-op without a browser", () => {
    expect(getKey()).toBeNull();
    expect(() => setKey("x")).not.toThrow();
  });
});
