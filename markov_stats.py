import os
import sqlite3
import sys
import time

from collections import Counter

INPUT_FILE = "full-text.txt"
DB_FILE = "markov.sqlite3"
MAX_PREFIX = 13
CHUNK_SIZE = 1 * 1024 * 1024
ALPHABET = set("абвгдежзийклмнопрстуфхцчшщъыьэюя")
ALLOWED = ALPHABET | {".", ",", " ", "!", "?"}


def normalize(text: str) -> str:
    text = text.lower().replace("ё", "е")
    return "".join(ch for ch in text if ch in ALLOWED)


def count_chunk(data, max_prefix):
    stats = {n: Counter() for n in range(max_prefix + 1)}
    L = len(data)

    stats[0].update(data)
    for n in range(1, max_prefix + 1):
        c = stats[n]
        for i in range(n, L):
            c[data[i-n:i+1]] += 1
    return stats


def merge_into_db(conn, stats):
    cur = conn.cursor()
    cur.execute("CREATE TEMP TABLE IF NOT EXISTS tmp "
                "(n INTEGER, prefix TEXT, next_ch TEXT, count INTEGER)")
    cur.execute("DELETE FROM tmp")

    for n, counter in stats.items():
        if n == 0:
            rows = [(0, "", ch, cnt) for ch, cnt in counter.items()]
        else:
            rows = [(n, key[:-1], key[-1], cnt) for key, cnt in counter.items()]
        cur.executemany("INSERT INTO tmp VALUES (?, ?, ?, ?)", rows)
    cur.execute("""
        INSERT OR REPLACE INTO ngrams (n, prefix, next_ch, count)
        SELECT t.n, t.prefix, t.next_ch,
               t.count + COALESCE(o.count, 0)
        FROM tmp t
        LEFT JOIN ngrams o
        ON o.n = t.n AND o.prefix = t.prefix AND o.next_ch = t.next_ch
    """)
    conn.commit()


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

    total_bytes = os.path.getsize(INPUT_FILE)
    processed = 0
    time_start = time.time()

    with open(INPUT_FILE, "r", encoding="utf-8", errors="ignore") as f:
        chunk_no = 0

        while True:
            raw = f.read(CHUNK_SIZE)
            if not raw:
                break
            chunk_no += 1
            data = carry + normalize(raw)
            carry = data[-MAX_PREFIX:]

            stats = count_chunk(data, MAX_PREFIX)
            merge_into_db(conn, stats)

            processed += len(raw.encode("utf-8", errors="ignore"))
            time_com = time.time() - time_start
            print(f"Кусок {chunk_no}: {processed/1e6:.1f}/{total_bytes/1e6:.1f} Mb "
                  f"{time_com:.0f} сек", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
