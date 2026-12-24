import random
import sqlite3

DB_FILE = "markov.sqlite"
MAX_PREFIX = 13
ALPHABET = set("абвгдежзийклмнопрстуфхцчшщъыьэюя")
ALLOWED = ALPHABET | {".", ",", " ", "!", "?"}


def normalize(text):
    text = text.lower().replace("ё", "е")
    return "".join(ch for ch in text if ch is ALLOWED)


class MarkGen:
    def __init__(self, db_file=DB_FILE):
        self.conn = sqlite3.connect(db_file)
        self.cur = self.conn.cursor()

    def get_next(self, context):
        for n in range(min(len(context), MAX_PREFIX), 0, -1):
            prefix = context[-n:]
            self.cur.execute(
                "SELECT next_ch, count FROM ngrams WHERE n = ? AND prefix = ?",
                (n, prefix),
            )
            rows = self.cur.fetchall()
            if rows:
                chars = [r[0] for r in rows]
                weights = [r[1] for r in rows]
                return random.choices(chars, weights=weights, k=1)[0]

        self.cur.execute("SELECT next_ch, count FROM ngrams WHERE n = 0")
        rows = self.cur.fetchall()
        chars = [r[0] for r in rows]
        weights = [r[1] for r in rows]
        return random.choices(chars, weights=weights, k=1)[0]

    def generate(self, seed, length=500):
        result = seed
        for _ in range(length):
            result += self.get_next(result)
        return result

    def close(self):
        self.conn.close()


def main():
    gen = MarkGen()
    print("=== Генератор текста (цепи Маркова, контекст до 13 символов) ===")
    print("Введите начало текста (только русские буквы, ., , ' ', !, ?).")
    print("Пустая строка + Enter — выход.")
    print()
    try:
        while True:
            seed = input("Начало текста: ")
            if not seed.strip():
                break
            seed = normalize(seed)
            length = input("Сколько символов сгенерировать [500]: ").strip()
            length = int(length) if length.isdigit() else 500

            text = gen.generate(seed, length)
            print()
            print("Результат:")
            print(text)
            print()
            print("-" * 60)
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        gen.close()
    print("Пока!")


if __name__ == "__main__":
    main()
