from openai import OpenAI

from app.core.config import get_settings
from app.rag.retriever import RetrievedBook

settings = get_settings()


class DeepSeekGenerator:
    def __init__(self) -> None:
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_api_base_url,
        )

    def generate_reply(
        self,
        user_message: str,
        history: list[dict[str, str]],
        recommendations: list[RetrievedBook],
    ) -> str:
        if not recommendations:
            return (
                "Aku belum menemukan buku yang cukup relevan dari data yang tersedia. "
                "Coba tambahkan preferensi genre, tema, atau mood bacaan yang kamu mau."
            )

        shortlist = []
        for idx, book in enumerate(recommendations, start=1):
            authors = ", ".join(book.authors[:2]) if book.authors else "Unknown"
            genres = ", ".join(book.genres[:4]) if book.genres else "N/A"
            description = (book.description or "").replace("\n", " ").strip()
            if len(description) > 280:
                description = description[:277] + "..."
            shortlist.append(
                f"{idx}. [{book.id}] {book.title} | author: {authors} | genres: {genres} | "
                f"rating: {book.average_rating or 'N/A'} | synopsis: {description or 'N/A'}"
            )

        system_prompt = (
            "Kamu adalah assistant rekomendasi buku. "
            "Gunakan HANYA daftar buku kandidat yang diberikan. "
            "Balas dalam Bahasa Indonesia dengan gaya natural, singkat, dan actionable. "
            "Jangan gunakan markdown seperti #, **, atau *; kalau perlu list, pakai bullet biasa dengan tanda -."
        )

        history_messages = [
            {"role": item["role"], "content": item["content"]}
            for item in history
            if item["role"] in {"user", "assistant"}
        ]

        user_prompt = (
            f"Preferensi user: {user_message}\n\n"
            "Daftar kandidat:\n"
            + "\n".join(shortlist)
            + "\n\nTugasmu:\n"
            "1) Jelaskan singkat kenapa 3-5 buku paling cocok.\n"
            "2) Sebutkan judul dan author dengan jelas.\n"
            "3) Tambahkan 1 pertanyaan follow-up untuk memperbaiki rekomendasi berikutnya."
        )

        messages = [{"role": "system", "content": system_prompt}, *history_messages, {"role": "user", "content": user_prompt}]

        try:
            response = self.client.chat.completions.create(
                model=settings.deepseek_model,
                messages=messages,
                temperature=0.4,
            )
            content = response.choices[0].message.content
            if content:
                return content.strip()
        except Exception:
            pass

        top = recommendations[:3]
        rendered = ", ".join(f"{book.title} ({', '.join(book.authors[:1]) or 'Unknown'})" for book in top)
        return (
            "Berikut rekomendasi awal yang paling relevan: "
            f"{rendered}. Kalau kamu mau, aku bisa lanjutkan dengan filter yang lebih spesifik "
            "(misalnya pace cerita, tingkat romance, atau ending)."
        )
