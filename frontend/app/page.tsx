import Link from "next/link";

const steps = [
  {
    n: "01",
    title: "Telusuri Katalog",
    body: "Jelajahi ribuan judul dengan rating dan genre yang jelas, dari klasik hingga rilisan terbaru.",
  },
  {
    n: "02",
    title: "Ngobrol dengan AI",
    body: "Ceritakan selera bacaanmu lewat chat. Asisten kami memahami mood, genre, dan ritme cerita yang kamu suka.",
  },
  {
    n: "03",
    title: "Dapat Rekomendasi",
    body: "Terima daftar buku yang dipilih khusus untukmu, lengkap dengan alasan kenapa cocok.",
  },
];

export default function Home() {
  return (
    <main>
      {/* Hero */}
      <section className="mx-auto max-w-6xl px-6 pb-20 pt-20 md:pt-28">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-block rounded-full border border-line bg-card px-4 py-1.5 text-xs font-medium uppercase tracking-widest text-muted">
            Rekomendasi buku berbasis AI
          </span>
          <h1 className="mt-6 font-serif text-5xl font-bold leading-[1.1] text-ink md:text-6xl">
            Temukan buku berikutnya
            <br />
            yang akan kamu <span className="text-accent">cintai</span>.
          </h1>
          <p className="mx-auto mt-6 max-w-xl text-lg leading-relaxed text-muted">
            Telusuri katalog pilihan kami, lalu biarkan asisten AI menemukan
            bacaan yang pas dengan seleramu, secepat mengobrol dengan teman.
          </p>
          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link
              href="/books"
              className="w-full rounded-full bg-accent px-8 py-3.5 text-center font-medium text-white transition hover:bg-accent-hover sm:w-auto"
            >
              Jelajahi Katalog
            </Link>
            <Link
              href="/books"
              className="w-full rounded-full border border-line bg-card px-8 py-3.5 text-center font-medium text-ink transition hover:border-ink/30 sm:w-auto"
            >
              Tanya Asisten AI
            </Link>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="border-y border-line bg-card">
        <div className="mx-auto max-w-6xl px-6 py-20">
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="font-serif text-3xl font-bold text-ink md:text-4xl">
              Cara kerjanya
            </h2>
            <p className="mt-3 text-muted">
              Tiga langkah sederhana menuju bacaan favorit berikutnya.
            </p>
          </div>
          <div className="mt-14 grid gap-8 md:grid-cols-3">
            {steps.map((s) => (
              <div key={s.n} className="text-center md:text-left">
                <span className="font-serif text-3xl font-bold text-gold">
                  {s.n}
                </span>
                <h3 className="mt-3 font-serif text-xl font-semibold text-ink">
                  {s.title}
                </h3>
                <p className="mt-2 leading-relaxed text-muted">{s.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-6xl px-6 py-24 text-center">
        <h2 className="mx-auto max-w-2xl font-serif text-3xl font-bold text-ink md:text-4xl">
          Siap menemukan buku berikutnya?
        </h2>
        <Link
          href="/books"
          className="mt-8 inline-block rounded-full bg-accent px-8 py-3.5 font-medium text-white transition hover:bg-accent-hover"
        >
          Mulai Sekarang
        </Link>
      </section>
    </main>
  );
}
