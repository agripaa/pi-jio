"use client";

import { useEffect, useState } from "react";
import BookCard from "@/components/BookCard";
import { listBooks, type BooksList } from "@/lib/api";

const PAGE_SIZE = 20;

export default function BooksPage() {
  const [q, setQ] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState<BooksList | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setPage(1);
  }, [q]);

  useEffect(() => {
    const t = setTimeout(() => {
      setLoading(true);
      setError(null);
      listBooks({ page, pageSize: PAGE_SIZE, q })
        .then(setData)
        .catch((e) => setError(String(e)))
        .finally(() => setLoading(false));
    }, 300);
    return () => clearTimeout(t);
  }, [q, page]);

  const totalPages = data
    ? Math.max(1, Math.ceil(data.total / data.page_size))
    : 1;

  return (
    <main className="mx-auto max-w-6xl px-6 py-12">
      {/* Page header */}
      <div className="border-b border-line pb-8">
        <h1 className="font-serif text-4xl font-bold text-ink">Katalog Buku</h1>
        <p className="mt-2 text-muted">
          Telusuri koleksi kami{data ? `: ${data.total.toLocaleString("id-ID")} judul` : ""}.
          Butuh saran? Tekan tombol <span className="text-accent">Tanya AI</span>{" "}
          di pojok kanan bawah.
        </p>

        <div className="relative mt-6 max-w-xl">
          <SearchIcon />
          <input
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Cari judul atau deskripsi…"
            className="w-full rounded-full border border-line bg-card py-3 pl-11 pr-4 outline-none transition focus:border-accent"
          />
        </div>
      </div>

      {/* Results */}
      <div className="mt-8">
        {error && (
          <p className="rounded-xl border border-line bg-card p-4 text-sm text-muted">
            Gagal memuat data: {error}. Pastikan backend berjalan di port 8000.
          </p>
        )}

        {loading && <BookGridSkeleton />}

        {!loading && data && data.items.length === 0 && !error && (
          <p className="py-16 text-center text-muted">
            Tidak ada buku yang cocok dengan pencarianmu.
          </p>
        )}

        {!loading && data && data.items.length > 0 && (
          <>
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {data.items.map((book) => (
                <BookCard key={book.id} book={book} />
              ))}
            </div>

            <div className="mt-10 flex items-center justify-center gap-6">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="rounded-full border border-line bg-card px-5 py-2 text-sm transition hover:border-ink/30 disabled:opacity-40"
              >
                ← Sebelumnya
              </button>
              <span className="text-sm text-muted">
                Halaman {data.page} dari {totalPages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page >= totalPages}
                className="rounded-full border border-line bg-card px-5 py-2 text-sm transition hover:border-ink/30 disabled:opacity-40"
              >
                Berikutnya →
              </button>
            </div>
          </>
        )}
      </div>
    </main>
  );
}

function SearchIcon() {
  return (
    <svg
      className="absolute left-4 top-1/2 -translate-y-1/2 text-muted"
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden
    >
      <circle cx="11" cy="11" r="7" stroke="currentColor" strokeWidth="2" />
      <path
        d="m20 20-3-3"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      />
    </svg>
  );
}

function BookGridSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => (
        <div
          key={i}
          className="h-44 animate-pulse rounded-xl border border-line bg-card"
        />
      ))}
    </div>
  );
}
