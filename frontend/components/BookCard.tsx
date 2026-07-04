import Link from "next/link";
import type { BookOut } from "@/lib/api";

export default function BookCard({ book }: { book: BookOut }) {
  return (
    <Link
      href={`/books/${book.id}`}
      className="group flex flex-col rounded-xl border border-line bg-card p-5 transition hover:-translate-y-0.5 hover:border-accent/40 hover:shadow-md"
    >
      <h3 className="font-serif text-lg font-semibold leading-snug text-ink line-clamp-2 group-hover:text-accent">
        {book.title}
      </h3>
      {book.authors.length > 0 && (
        <p className="mt-1 text-sm text-muted line-clamp-1">
          {book.authors.join(", ")}
        </p>
      )}

      {book.genres.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {book.genres.slice(0, 3).map((g) => (
            <span
              key={g}
              className="rounded-full bg-accent-soft px-2.5 py-0.5 text-xs text-accent"
            >
              {g}
            </span>
          ))}
        </div>
      )}

      <div className="mt-4 flex items-center gap-3 border-t border-line pt-3 text-sm">
        {book.average_rating != null && (
          <span className="font-medium text-gold">
            ★ {book.average_rating.toFixed(2)}
          </span>
        )}
        {book.publication_year != null && (
          <span className="text-muted">{book.publication_year}</span>
        )}
      </div>
    </Link>
  );
}
