import sqlite3
import datetime

DB_NAME = "phishing_detection.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS comparisons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        original_domain TEXT NOT NULL,
        suspicious_domain TEXT NOT NULL,
        final_score REAL,
        tag_score REAL,
        css_score REAL,
        simhash_score REAL,
        ssim_score REAL,
        logo_score REAL,
        text_jaccard_score REAL,
        created_at TIMESTAMP,
        UNIQUE(original_domain, suspicious_domain)
    );
    """)

    conn.commit()
    conn.close()
    print("[DB] Initialized with comparison scores only.")

def get_saved_score(original_domain, suspicious_domain):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT final_score, tag_score, css_score, simhash_score, ssim_score, logo_score, text_jaccard_score
    FROM comparisons
    WHERE original_domain = ? AND suspicious_domain = ?
    """, (original_domain, suspicious_domain))

    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    else:
        return None

def save_comparison_score(original_domain, suspicious_domain, scores):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO comparisons (original_domain, suspicious_domain, final_score, tag_score, css_score,
                             simhash_score, ssim_score, logo_score, text_jaccard_score, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(original_domain, suspicious_domain) DO UPDATE SET
        final_score=excluded.final_score,
        tag_score=excluded.tag_score,
        css_score=excluded.css_score,
        simhash_score=excluded.simhash_score,
        ssim_score=excluded.ssim_score,
        logo_score=excluded.logo_score,
        text_jaccard_score=excluded.text_jaccard_score,
        created_at=excluded.created_at
    """, (
        original_domain,
        suspicious_domain,
        scores.get("final_score", 0),
        scores.get("tag_score", 0),
        scores.get("css_score", 0),
        scores.get("simhash_score", 0),
        scores.get("ssim_score", 0),
        scores.get("logo_score", 0),
        scores.get("text_jaccard_score", 0),
        datetime.datetime.now()
    ))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
