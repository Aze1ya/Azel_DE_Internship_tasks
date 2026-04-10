import re
import json
import psycopg2

DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "dbname":   "task_1",
    "user":     "postgres",
}

INPUT_FILE = "task1_d.json"
TABLE_NAME = "sh.books"

def ruby_hash_to_json(text):
    return re.sub(r':(\w+)=>', r'"\1":', text)

def parse_price(price_str):
    if price_str.startswith('$'):
        currency = 'USD'
    elif price_str.startswith('€'):
        currency = 'EUR'
    else:
        currency = 'USD' 
    amount = float(re.sub(r'[^\d.]', '', price_str))
    return amount, currency
 
def load_file(path):
    with open(path, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    data = json.loads(ruby_hash_to_json(raw))

    for book in data:
        book['price'], book['currency'] = parse_price(book['price'])

    return data

def create_table(cur):
    cur.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id        NUMERIC       PRIMARY KEY,
            title     VARCHAR(255)  NOT NULL,
            author    VARCHAR(255)  NOT NULL,
            genre     VARCHAR(100),
            publisher VARCHAR(255),
            year      SMALLINT,
            price     NUMERIC(10,2),
            currency  CHAR(3)
        );
    """)
    print(f"Table '{TABLE_NAME}' is ready.")

def insert_books(cur, data):
    sql = f"""
        INSERT INTO {TABLE_NAME} (id, title, author, genre, publisher, year, price, currency)
        VALUES (%(id)s, %(title)s, %(author)s, %(genre)s, %(publisher)s, %(year)s, %(price)s, %(currency)s)
        ON CONFLICT (id) DO NOTHING;
    """

    inserted = 0
    skipped  = 0

    for book in data:
        cur.execute(sql, book)
        if cur.rowcount:
            inserted += 1
        else:
            skipped += 1

    return inserted, skipped

def main():
    data = load_file(INPUT_FILE)
    conn = psycopg2.connect(**DB_CONFIG)
    cur  = conn.cursor()
    create_table(cur)
    inserted, skipped = insert_books(cur, data)
    conn.commit()
    print(f"Ready! Inserted: {inserted}, skipped (duplicates): {skipped}")
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()