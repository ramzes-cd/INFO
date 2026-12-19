import os
import sys

INPUT_FILE = "full-text.txt"
DB_FILE = "markov.sqlite3"
MAX_PREFIX = 13
CHUNK_SIZE = 1 * 1024 * 1024
ALPHABET = set("абвгдежзийклмнопрстуфхцчшщъыьэюя")
ALLOWED = ALPHABET | {".", ",", " ", "!", "?"}


def main():
    if not os.path.exists(INPUT_FILE):
        sys.exit("Нет файла")


if __name__ == "__main__":
    main()
