// Thin client for the BookMatch AI FastAPI backend. No generated client — three
// helpers cover every endpoint the UI uses. ponytail: hand-written fetch, swap
// for an openapi client only if the surface grows.

function apiBase() {
  const configured = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  if (configured) return configured.replace(/\/$/, "");
  if (typeof window !== "undefined") return "";

  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL?.trim();
  if (siteUrl) return siteUrl.replace(/\/$/, "");
  return "http://127.0.0.1:8000";
}

function apiUrl(path: string) {
  return `${apiBase()}${path}`;
}

export type BookOut = {
  id: number;
  source_book_id: string;
  title: string;
  authors: string[];
  genres: string[];
  description: string | null;
  average_rating: number | null;
  ratings_count: number | null;
  publication_year: number | null;
  publisher: string | null;
  language_code: string | null;
};

export type BooksList = {
  items: BookOut[];
  total: number;
  page: number;
  page_size: number;
};

export type Recommendation = {
  book: BookOut;
  score: number;
  reason: string;
};

export type ChatResponse = {
  session_id: string;
  reply: string;
  recommendations: Recommendation[];
};

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(apiUrl(path), { cache: "no-store" });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export async function listBooks(opts: {
  page?: number;
  pageSize?: number;
  q?: string;
}): Promise<BooksList> {
  const params = new URLSearchParams();
  params.set("page", String(opts.page ?? 1));
  params.set("page_size", String(opts.pageSize ?? 20));
  if (opts.q && opts.q.trim()) params.set("q", opts.q.trim());
  return getJson<BooksList>(`/api/books?${params.toString()}`);
}

export async function getBook(id: number | string): Promise<BookOut> {
  return getJson<BookOut>(`/api/books/${id}`);
}

export async function sendChat(opts: {
  message: string;
  sessionId: string | null;
  topK?: number;
}): Promise<ChatResponse> {
  const res = await fetch(apiUrl("/api/chat"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: opts.message,
      session_id: opts.sessionId,
      top_k: opts.topK ?? 5,
    }),
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}
