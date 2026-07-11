import datetime
from typing import Optional, Dict, Any

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from config import get_database_uri, SQLALCHEMY_ENGINE_OPTIONS


Base = declarative_base()


class Comparison(Base):
    __tablename__ = "comparisons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    original_domain = Column(String(255), nullable=False)
    suspicious_domain = Column(String(255), nullable=False)
    final_score = Column(Float)
    tag_score = Column(Float)
    css_score = Column(Float)
    simhash_score = Column(Float)
    ssim_score = Column(Float)
    logo_score = Column(Float)
    text_jaccard_score = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("original_domain", "suspicious_domain", name="uq_comp_pair"),
    )


_ENGINE = create_engine(get_database_uri(), **SQLALCHEMY_ENGINE_OPTIONS)
SessionLocal = sessionmaker(bind=_ENGINE, expire_on_commit=False)


def init_db() -> None:
    Base.metadata.create_all(_ENGINE)
    print("[DB] Initialized (SQLAlchemy).")


def get_saved_score(original_domain: str, suspicious_domain: str) -> Optional[Dict[str, Any]]:
    with SessionLocal() as session:  # type: Session
        row: Optional[Comparison] = (
            session.query(Comparison)
            .filter(Comparison.original_domain == original_domain)
            .filter(Comparison.suspicious_domain == suspicious_domain)
            .one_or_none()
        )
        if not row:
            return None
        return {
            "final_score": row.final_score,
            "tag_score": row.tag_score,
            "css_score": row.css_score,
            "simhash_score": row.simhash_score,
            "ssim_score": row.ssim_score,
            "logo_score": row.logo_score,
            "text_jaccard_score": row.text_jaccard_score,
        }


def save_comparison_score(original_domain: str, suspicious_domain: str, scores: Dict[str, Any]) -> None:
    now = datetime.datetime.utcnow()
    with SessionLocal() as session:  # type: Session
        row: Optional[Comparison] = (
            session.query(Comparison)
            .filter(Comparison.original_domain == original_domain)
            .filter(Comparison.suspicious_domain == suspicious_domain)
            .one_or_none()
        )

        if not row:
            row = Comparison(
                original_domain=original_domain,
                suspicious_domain=suspicious_domain,
            )
            session.add(row)

        row.final_score = scores.get("final_score", 0.0)
        row.tag_score = scores.get("tag_score", 0.0)
        row.css_score = scores.get("css_score", 0.0)
        row.simhash_score = scores.get("simhash_score", 0.0)
        row.ssim_score = scores.get("ssim_score", 0.0)
        row.logo_score = scores.get("logo_score", 0.0)
        row.text_jaccard_score = scores.get("text_jaccard_score", 0.0)
        row.created_at = now

        session.commit()


if __name__ == "__main__":
    init_db()
