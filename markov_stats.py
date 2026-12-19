import os
import sqlite3
import sys

INPUT_FILE = "full-text.txt"
DB_FILE = "markov.sqlite3"
MAX_PREFIX = 13
CHUNK_SIZE = 1 * 1024 * 1024
ALPHABET = set("абвгдежзийклмнопрстуфхцчшщъыьэюя")
ALLOWED = ALPHABET | {".", ",", " ", "!", "?"}


def init_db(db_file):
    if os.path.exists(db_file):
        os.remove(db_file)
    conn = sqlite3.connect(db_file)
    conn.execute("""
        CREATE TABLE ngrams (
        n INTEGER NOT NULL,
        prefix TEXT NOT NULL,
        next_ch TEXT NOT NULL,
        count INTEGER NOT NULL,
        PRIMARY KEY (n, prefix, next_ch)
        )
    """)
    conn.execute("CREATE INDEX ind_n_pref ON ngrams(n, prefix)")
    conn.commit()
    return conn


def main():
    if not os.path.exists(INPUT_FILE):
        sys.exit("Нет файла")
    conn = init_db(DB_FILE)
    carry = ""



if __name__ == "__main__":
    main()
