import os
import sqlite3
import pymysql


SQLITE_DB = os.environ.get("SQLITE_DB", "phishing_detection.db")
MYSQL_HOST = os.environ.get("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.environ.get("MYSQL_PORT", "3306"))
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
MYSQL_DB = os.environ.get("MYSQL_DB", "phishdb")


def ensure_tables(mysql_conn):
    ddl = """
    CREATE TABLE IF NOT EXISTS comparisons (
      id BIGINT AUTO_INCREMENT PRIMARY KEY,
      original_domain VARCHAR(255) NOT NULL,
      suspicious_domain VARCHAR(255) NOT NULL,
      final_score FLOAT,
      tag_score FLOAT,
      css_score FLOAT,
      simhash_score FLOAT,
      ssim_score FLOAT,
      logo_score FLOAT,
      text_jaccard_score FLOAT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      UNIQUE KEY uq_comp_pair (original_domain, suspicious_domain)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    with mysql_conn.cursor() as c:
        c.execute(ddl)
    mysql_conn.commit()


def migrate_comparisons():
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_conn.row_factory = sqlite3.Row
    s_cur = sqlite_conn.cursor()

    mysql_conn = pymysql.connect(
        host=MYSQL_HOST, port=MYSQL_PORT, user=MYSQL_USER,
        password=MYSQL_PASSWORD, db=MYSQL_DB, charset="utf8mb4"
    )

    try:
        ensure_tables(mysql_conn)
        s_cur.execute("SELECT original_domain, suspicious_domain, final_score, tag_score, css_score, simhash_score, ssim_score, logo_score, text_jaccard_score, created_at FROM comparisons")
        rows = s_cur.fetchall()

        inserted = 0
        with mysql_conn.cursor() as mc:
            for r in rows:
                mc.execute(
                    """
                    INSERT INTO comparisons (original_domain, suspicious_domain, final_score, tag_score, css_score,
                        simhash_score, ssim_score, logo_score, text_jaccard_score, created_at)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON DUPLICATE KEY UPDATE
                        final_score=VALUES(final_score),
                        tag_score=VALUES(tag_score),
                        css_score=VALUES(css_score),
                        simhash_score=VALUES(simhash_score),
                        ssim_score=VALUES(ssim_score),
                        logo_score=VALUES(logo_score),
                        text_jaccard_score=VALUES(text_jaccard_score),
                        created_at=VALUES(created_at)
                    """,
                    (
                        r["original_domain"], r["suspicious_domain"], r["final_score"], r["tag_score"], r["css_score"],
                        r["simhash_score"], r["ssim_score"], r["logo_score"], r["text_jaccard_score"], r["created_at"]
                    )
                )
                inserted += 1
        mysql_conn.commit()
        print(f"[MIGRATE] Upserted {inserted} comparison rows → MySQL {MYSQL_DB}.")
    finally:
        sqlite_conn.close()
        mysql_conn.close()


if __name__ == "__main__":
    migrate_comparisons()


