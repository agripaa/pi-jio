import re
from dataclasses import dataclass
from enum import Enum


class ChatIntent(str, Enum):
    BOOK_RECOMMENDATION = "book_recommendation"
    GREETING = "greeting"
    SMALL_TALK = "small_talk"
    OUT_OF_SCOPE = "out_of_scope"
    UNCLEAR = "unclear"


@dataclass
class IntentDecision:
    intent: ChatIntent
    reply: str | None = None


class IntentService:
    GREETING_WORDS = {
        "halo",
        "hallo",
        "hai",
        "hi",
        "hello",
        "hey",
        "pagi",
        "siang",
        "sore",
        "malam",
        "permisi",
    }

    THANKS_WORDS = {
        "makasih",
        "terimakasih",
        "terima",
        "thanks",
        "thankyou",
        "thank",
    }

    BOOK_KEYWORDS = {
        "buku",
        "book",
        "novel",
        "bacaan",
        "baca",
        "rekomendasi",
        "recommendation",
        "genre",
        "penulis",
        "author",
        "goodreads",
        "rating",
        "review",
        "plot",
        "twist",
        "ending",
        "tokoh",
        "karakter",
        "story",
        "cerita",
        "series",
        "sekuel",
        "thriller",
        "mystery",
        "crime",
        "romance",
        "fantasy",
        "horror",
        "history",
        "biography",
        "biografi",
        "young",
        "adult",
        "dnf",
    }

    OUT_OF_SCOPE_KEYWORDS = {
        "mtk",
        "matematika",
        "math",
        "aljabar",
        "integral",
        "turunan",
        "fisika",
        "kimia",
        "biologi",
        "kalkulus",
        "programming",
        "coding",
        "ngoding",
        "javascript",
        "typescript",
        "python",
        "java",
        "golang",
        "cuaca",
        "weather",
        "saham",
        "crypto",
        "bitcoin",
        "politik",
        "presiden",
    }

    HOW_ARE_YOU_PHRASES = {
        "apa kabar",
        "gimana kabar",
        "bagaimana kabar",
        "kabar kamu",
        "kabar mu",
        "lagi apa",
        "sedang apa",
    }

    IDENTITY_PHRASES = {
        "siapa kamu",
        "kamu siapa",
        "apa kamu",
    }

    @staticmethod
    def _normalize_text(message: str) -> str:
        text = message.lower().strip()
        text = re.sub(r"\s+", " ", text)
        return text

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text)

    @staticmethod
    def _contains_phrase(text: str, phrases: set[str]) -> bool:
        return any(phrase in text for phrase in phrases)

    def _has_book_signal(self, text: str, tokens: set[str]) -> bool:
        if tokens & self.BOOK_KEYWORDS:
            return True

        phrase_signals = {
            "rekomendasi buku",
            "saran buku",
            "mau baca",
            "cari bacaan",
            "cari buku",
            "book rec",
            "book recommendation",
        }
        if self._contains_phrase(text, phrase_signals):
            return True

        preference_pattern = re.compile(
            r"\b(aku|saya|gw|gue)\s+(suka|mau|ingin)\b.*\b(plot|cerita|novel|bacaan|genre|romance|thriller|fantasy|mystery)\b"
        )
        return bool(preference_pattern.search(text))

    def classify(self, message: str) -> ChatIntent:
        text = self._normalize_text(message)
        tokens = set(self._tokenize(text))

        if not tokens:
            return ChatIntent.UNCLEAR

        has_book_signal = self._has_book_signal(text, tokens)

        if has_book_signal:
            return ChatIntent.BOOK_RECOMMENDATION

        if self._contains_phrase(text, self.HOW_ARE_YOU_PHRASES):
            return ChatIntent.SMALL_TALK

        if self._contains_phrase(text, self.IDENTITY_PHRASES):
            return ChatIntent.SMALL_TALK

        if tokens & self.THANKS_WORDS:
            return ChatIntent.SMALL_TALK

        greeting_overlap = tokens & self.GREETING_WORDS
        if greeting_overlap and len(tokens) <= 6:
            return ChatIntent.GREETING

        if tokens & self.OUT_OF_SCOPE_KEYWORDS:
            return ChatIntent.OUT_OF_SCOPE

        if "?" in text and not has_book_signal:
            return ChatIntent.OUT_OF_SCOPE

        return ChatIntent.UNCLEAR

    def route(self, message: str) -> IntentDecision:
        intent = self.classify(message)
        text = self._normalize_text(message)
        tokens = set(self._tokenize(text))

        if intent == ChatIntent.BOOK_RECOMMENDATION:
            return IntentDecision(intent=intent)

        if intent == ChatIntent.GREETING:
            return IntentDecision(
                intent=intent,
                reply=(
                    "Halo juga. Aku siap bantu rekomendasi buku. "
                    "Kamu lagi pengin genre apa, atau mood baca seperti apa?"
                ),
            )

        if intent == ChatIntent.SMALL_TALK:
            if tokens & self.THANKS_WORDS:
                return IntentDecision(
                    intent=intent,
                    reply=(
                        "Sama-sama. Kalau mau, aku siap lanjut bantu rekomendasi buku sesuai selera kamu."
                    ),
                )

            if self._contains_phrase(text, self.IDENTITY_PHRASES):
                return IntentDecision(
                    intent=intent,
                    reply=(
                        "Aku asisten rekomendasi buku di sistem ini. "
                        "Aku bisa bantu cari bacaan berdasarkan genre, tema, atau mood yang kamu mau."
                    ),
                )

            return IntentDecision(
                intent=intent,
                reply=(
                    "Aku baik, makasih sudah nyapa. "
                    "Kalau kamu mau, lanjut kasih preferensi buku (genre, tema, atau pace cerita) "
                    "biar aku rekomendasikan yang paling cocok."
                ),
            )

        if intent == ChatIntent.OUT_OF_SCOPE:
            return IntentDecision(
                intent=intent,
                reply=(
                    "Aku fokus untuk rekomendasi buku di sistem ini, jadi belum bisa bantu untuk topik di luar buku. "
                    "Kalau mau, tulis preferensi bacaanmu dan aku akan kasih rekomendasi yang relevan."
                ),
            )

        return IntentDecision(
            intent=ChatIntent.UNCLEAR,
            reply=(
                "Aku siap bantu rekomendasi buku, tapi pesannya masih belum jelas konteks bukunya. "
                "Coba tulis genre, tema, atau contoh buku yang kamu suka."
            ),
        )
