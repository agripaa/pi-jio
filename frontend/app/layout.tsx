import type { Metadata } from "next";
import { Inter, Playfair_Display } from "next/font/google";
import Link from "next/link";
import ChatWidget from "@/components/ChatWidget";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const playfair = Playfair_Display({
  subsets: ["latin"],
  variable: "--font-playfair",
});

const siteTitle = "BookMatch";
const siteDescription = "Katalog buku dengan asisten rekomendasi berbasis AI.";

export const metadata: Metadata = {
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  ),
  title: {
    default: siteTitle,
    template: `%s | ${siteTitle}`,
  },
  description: siteDescription,
  openGraph: {
    title: siteTitle,
    description: siteDescription,
    siteName: siteTitle,
    locale: "id_ID",
    type: "website",
  },
  twitter: {
    card: "summary",
    title: siteTitle,
    description: siteDescription,
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="id" className={`${inter.variable} ${playfair.variable}`}>
      <body>
        <header className="sticky top-0 z-30 border-b border-line bg-paper/80 backdrop-blur">
          <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
            <Link
              href="/"
              className="font-serif text-xl font-bold tracking-tight text-ink"
            >
              BookMatch
            </Link>
            <div className="flex items-center gap-6 text-sm">
              <Link href="/" className="text-muted transition hover:text-ink">
                Beranda
              </Link>
              <Link
                href="/books"
                className="rounded-full bg-accent px-4 py-2 font-medium text-white transition hover:bg-accent-hover"
              >
                Jelajahi Katalog
              </Link>
            </div>
          </nav>
        </header>
        {children}
        <ChatWidget />
        <footer className="border-t border-line">
          <div className="mx-auto flex max-w-6xl flex-col items-center gap-1 px-6 py-8 text-center text-sm text-muted">
            <p className="font-serif text-base text-ink">BookMatch</p>
            <p>Temukan buku berikutnya yang akan kamu Sukai!.</p>
          </div>
        </footer>
      </body>
    </html>
  );
}
