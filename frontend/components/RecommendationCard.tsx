import Link from "next/link";
import type { Recommendation } from "@/lib/api";

export default function RecommendationCard({ rec }: { rec: Recommendation }) {
  const { book, score, reason } = rec;
  return (
    <div className="rounded-xl border border-line bg-paper p-3.5">
      <div className="flex items-start justify-between gap-2">
        <Link
          href={`/books/${book.id}`}
          className="font-serif font-semibold leading-snug text-ink hover:text-accent"
        >
          {book.title}
        </Link>
        <span className="shrink-0 rounded-full bg-accent-soft px-2 py-0.5 text-xs font-medium text-accent">
          {(score * 100).toFixed(0)}%
        </span>
      </div>
      {book.authors.length > 0 && (
        <p className="mt-0.5 text-xs text-muted">{book.authors.join(", ")}</p>
      )}
      <p className="mt-2 text-xs leading-relaxed text-muted">{reason}</p>
    </div>
  );
}
