import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Katalog Buku",
  description:
    "Telusuri katalog BookMatch dan temukan buku berdasarkan judul, genre, rating, dan rekomendasi AI.",
  openGraph: {
    title: "Katalog Buku | BookMatch",
    description:
      "Telusuri katalog BookMatch dan temukan buku berdasarkan judul, genre, rating, dan rekomendasi AI.",
  },
  twitter: {
    card: "summary",
    title: "Katalog Buku | BookMatch",
    description:
      "Telusuri katalog BookMatch dan temukan buku berdasarkan judul, genre, rating, dan rekomendasi AI.",
  },
};

export default function BooksLayout({
  children,
}: {
  children: ReactNode;
}) {
  return children;
}
