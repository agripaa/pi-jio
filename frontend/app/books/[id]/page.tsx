import Link from "next/link";
import { getBook } from "@/lib/api";

export default async function BookDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  let book;
  try {
    book = await getBook(id);
  } catch {
    return (
      <main className="mx-auto max-w-3xl px-6 py-16">
        <Link href="/books" className="text-sm text-accent hover:underline">
          ← Kembali ke katalog
        </Link>
        <p className="mt-8 text-muted">Buku tidak ditemukan.</p>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-12">
      <Link href="/books" className="text-sm text-accent hover:underline">
        ← Kembali ke katalog
      </Link>

      <h1 className="mt-6 font-serif text-4xl font-bold leading-tight text-ink">
        {book.title}
      </h1>
      {book.authors.length > 0 && (
        <p className="mt-2 text-lg text-muted">oleh {book.authors.join(", ")}</p>
      )}

      <div className="mt-5 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-muted">
        {book.average_rating != null && (
          <span className="font-medium text-gold">
            ★ {book.average_rating.toFixed(2)}
            {book.ratings_count != null &&
              ` · ${book.ratings_count.toLocaleString("id-ID")} rating`}
          </span>
        )}
        {book.publication_year != null && <span>Terbit {book.publication_year}</span>}
        {book.publisher && <span>{book.publisher}</span>}
        {book.language_code && (
          <span className="uppercase">{book.language_code}</span>
        )}
      </div>

      {book.genres.length > 0 && (
        <div className="mt-5 flex flex-wrap gap-2">
          {book.genres.map((g) => (
            <span
              key={g}
              className="rounded-full bg-accent-soft px-3 py-1 text-xs text-accent"
            >
              {g}
            </span>
          ))}
        </div>
      )}

      {book.description && (
        <div className="mt-8 border-t border-line pt-8">
          <p className="whitespace-pre-line leading-relaxed text-ink/80">
            {book.description}
          </p>
        </div>
      )}
    </main>
  );
}
