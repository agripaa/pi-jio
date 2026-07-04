"use client";

import { Fragment, useEffect, useRef, useState } from "react";
import RecommendationCard from "@/components/RecommendationCard";
import { sendChat, type Recommendation } from "@/lib/api";

const STORAGE_KEY = "bookmatch-chat-session";

type Msg = {
  role: "user" | "assistant";
  content: string;
  recommendations?: Recommendation[];
};

type StoredChat = {
  open: boolean;
  messages: Msg[];
  sessionId: string | null;
  input: string;
};

export default function ChatWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [hydrated, setHydrated] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    try {
      const raw = window.sessionStorage.getItem(STORAGE_KEY);
      if (!raw) {
        setHydrated(true);
        return;
      }

      const saved = JSON.parse(raw) as StoredChat;
      setOpen(Boolean(saved.open));
      setMessages(Array.isArray(saved.messages) ? saved.messages : []);
      setSessionId(saved.sessionId ?? null);
      setInput(typeof saved.input === "string" ? saved.input : "");
    } catch {
      window.sessionStorage.removeItem(STORAGE_KEY);
    } finally {
      setHydrated(true);
    }
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, open]);

  useEffect(() => {
    if (!hydrated) return;

    const payload: StoredChat = {
      open,
      messages,
      sessionId,
      input,
    };
    window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
  }, [hydrated, input, messages, open, sessionId]);

  async function handleSend() {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: text }]);
    setLoading(true);
    try {
      const res = await sendChat({ message: text, sessionId });
      setSessionId(res.session_id);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: res.reply,
          recommendations: res.recommendations,
        },
      ]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: `Maaf, asisten sedang tidak tersedia (${e}). Pastikan backend berjalan.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {/* Floating launcher */}
      <button
        onClick={() => setOpen(true)}
        aria-label="Buka asisten AI"
        className={`fixed bottom-6 right-6 z-40 flex items-center gap-2 rounded-full bg-accent px-5 py-3.5 text-white shadow-lg transition hover:bg-accent-hover ${
          open ? "pointer-events-none opacity-0" : "opacity-100"
        }`}
      >
        <ChatIcon />
        <span className="text-sm font-medium">Tanya AI</span>
      </button>

      {/* Panel */}
      {open && (
        <div className="fixed inset-0 z-50 sm:inset-auto sm:bottom-6 sm:right-6">
          {/* backdrop on mobile only */}
          <div
            onClick={() => setOpen(false)}
            className="absolute inset-0 bg-ink/30 sm:hidden"
          />
          <div className="absolute bottom-0 left-0 right-0 flex h-[85vh] flex-col rounded-t-2xl border border-line bg-card shadow-2xl sm:static sm:h-[600px] sm:w-[400px] sm:rounded-2xl">
            {/* header */}
            <div className="flex items-center justify-between border-b border-line px-5 py-4">
              <div>
                <p className="font-serif text-lg font-semibold text-ink">
                  Asisten BookMatch
                </p>
                <p className="text-xs text-muted">
                  Ceritakan buku seperti apa yang kamu cari
                </p>
              </div>
              <button
                onClick={() => setOpen(false)}
                aria-label="Tutup"
                className="rounded-full p-1.5 text-muted transition hover:bg-paper hover:text-ink"
              >
                <CloseIcon />
              </button>
            </div>

            {/* messages */}
            <div className="scroll-soft flex-1 space-y-4 overflow-y-auto px-5 py-4">
              {messages.length === 0 && (
                <div className="rounded-xl bg-accent-soft p-4 text-sm text-ink">
                  Hai! 👋 Coba ketik sesuatu seperti{" "}
                  <span className="font-medium">
                    &quot;Aku suka thriller dengan plot twist dan pace
                    cepat&quot;
                  </span>{" "}
                  dan aku akan carikan bukunya.
                </div>
              )}

              {messages.map((m, i) => (
                <div key={i}>
                  <div
                    className={`flex ${
                      m.role === "user" ? "justify-end" : "justify-start"
                    }`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                        m.role === "user"
                          ? "whitespace-pre-line rounded-br-sm bg-accent text-white"
                          : "rounded-bl-sm bg-paper text-ink"
                      }`}
                    >
                      {m.role === "assistant" ? (
                        <FormattedAssistantMessage content={m.content} />
                      ) : (
                        m.content
                      )}
                    </div>
                  </div>
                  {m.recommendations && m.recommendations.length > 0 && (
                    <div className="mt-3 space-y-2.5">
                      {m.recommendations.map((rec) => (
                        <RecommendationCard key={rec.book.id} rec={rec} />
                      ))}
                    </div>
                  )}
                </div>
              ))}

              {loading && (
                <p className="text-sm text-muted">Mencari buku untukmu…</p>
              )}
              <div ref={bottomRef} />
            </div>

            {/* composer */}
            <div className="flex items-center gap-2 border-t border-line px-4 py-3">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSend();
                }}
                placeholder="Tulis pesan…"
                className="flex-1 rounded-full border border-line bg-paper px-4 py-2.5 text-sm outline-none transition focus:border-accent"
              />
              <button
                onClick={handleSend}
                disabled={loading || !input.trim()}
                aria-label="Kirim"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-accent text-white transition hover:bg-accent-hover disabled:opacity-40"
              >
                <SendIcon />
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

type MessageBlock =
  | { type: "heading"; level: 1 | 2 | 3; text: string }
  | { type: "unordered-list" | "ordered-list"; items: string[] }
  | { type: "paragraph"; lines: string[] };

function FormattedAssistantMessage({ content }: { content: string }) {
  const blocks = parseMessageBlocks(content);

  return (
    <div className="space-y-3">
      {blocks.map((block, index) => {
        switch (block.type) {
          case "heading":
            return (
              <p
                key={index}
                className={
                  block.level === 1
                    ? "font-serif text-base font-semibold"
                    : "font-medium text-ink"
                }
              >
                {renderInline(block.text)}
              </p>
            );

          case "ordered-list":
          case "unordered-list": {
            const ListTag = block.type === "ordered-list" ? "ol" : "ul";
            return (
              <ListTag
                key={index}
                className={`space-y-1.5 pl-5 marker:text-accent ${
                  block.type === "ordered-list" ? "list-decimal" : "list-disc"
                }`}
              >
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex}>{renderInline(item)}</li>
                ))}
              </ListTag>
            );
          }

          case "paragraph":
            return (
              <p key={index}>
                {block.lines.map((line, lineIndex) => (
                  <Fragment key={lineIndex}>
                    {lineIndex > 0 && <br />}
                    {renderInline(line)}
                  </Fragment>
                ))}
              </p>
            );
        }
      })}
    </div>
  );
}

function parseMessageBlocks(content: string): MessageBlock[] {
  const lines = content.replace(/\r/g, "").split("\n");
  const blocks: MessageBlock[] = [];
  let index = 0;

  while (index < lines.length) {
    const line = lines[index].trim();

    if (!line) {
      index += 1;
      continue;
    }

    const heading = line.match(/^(#{1,3})\s+(.+)$/);
    if (heading) {
      blocks.push({
        type: "heading",
        level: heading[1].length as 1 | 2 | 3,
        text: heading[2].trim(),
      });
      index += 1;
      continue;
    }

    const listItem = getListItem(line);
    if (listItem) {
      const items = [listItem.text];
      const listType =
        listItem.type === "ordered" ? "ordered-list" : "unordered-list";
      index += 1;

      while (index < lines.length) {
        const nextLine = lines[index].trim();
        if (!nextLine) {
          index += 1;
          break;
        }

        const nextItem = getListItem(nextLine);
        if (nextItem) {
          if (nextItem.type !== listItem.type) break;
          items.push(nextItem.text);
          index += 1;
          continue;
        }

        if (nextLine.match(/^(#{1,3})\s+/)) break;
        items[items.length - 1] = `${items[items.length - 1]} ${nextLine}`;
        index += 1;
      }

      blocks.push({ type: listType, items });
      continue;
    }

    const paragraph = [line];
    index += 1;

    while (index < lines.length) {
      const nextLine = lines[index].trim();
      if (!nextLine) {
        index += 1;
        break;
      }
      if (nextLine.match(/^(#{1,3})\s+/) || getListItem(nextLine)) break;
      paragraph.push(nextLine);
      index += 1;
    }

    blocks.push({ type: "paragraph", lines: paragraph });
  }

  return blocks.length > 0 ? blocks : [{ type: "paragraph", lines: [content] }];
}

function getListItem(line: string) {
  const bullet = line.match(/^[-*•]\s+(.+)$/);
  if (bullet) return { type: "unordered" as const, text: bullet[1].trim() };

  const ordered = line.match(/^\d+[.)]\s+(.+)$/);
  if (ordered) return { type: "ordered" as const, text: ordered[1].trim() };

  return null;
}

function renderInline(text: string) {
  return text
    .split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g)
    .filter(Boolean)
    .map((part, index) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return (
          <strong key={index} className="font-semibold">
            {part.slice(2, -2)}
          </strong>
        );
      }

      if (part.startsWith("*") && part.endsWith("*")) {
        return (
          <em key={index} className="italic">
            {part.slice(1, -1)}
          </em>
        );
      }

      return <Fragment key={index}>{part}</Fragment>;
    });
}

function ChatIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
      <path
        d="M21 11.5a8.38 8.38 0 0 1-8.5 8.5 8.5 8.5 0 0 1-3.7-.85L3 21l1.85-5.8A8.5 8.5 0 1 1 21 11.5Z"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function CloseIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
      <path
        d="M18 6 6 18M6 6l12 12"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  );
}

function SendIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
      <path
        d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7Z"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
