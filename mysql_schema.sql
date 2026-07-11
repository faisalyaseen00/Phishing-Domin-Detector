-- MySQL schema for Phishing Domain Detector (initial minimal step)
-- Engine/charset
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS=0;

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

-- domains
CREATE TABLE IF NOT EXISTS domains (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  domain VARCHAR(255) NOT NULL UNIQUE,
  registrant JSON NULL,
  first_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
  last_seen DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  is_live BOOLEAN DEFAULT FALSE,
  last_checked DATETIME NULL,
  notes TEXT,
  INDEX(domain),
  INDEX(is_live),
  INDEX(last_seen)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- snapshots
CREATE TABLE IF NOT EXISTS snapshots (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  domain_id BIGINT NOT NULL,
  url VARCHAR(2083) NOT NULL,
  fetched_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  http_status SMALLINT,
  headers JSON,
  html LONGTEXT,
  tag_counts JSON,
  css_hashes JSON,
  js_hashes JSON,
  favicon_hash VARCHAR(128),
  logo_hash VARCHAR(128),
  screenshot_path VARCHAR(512),
  ocr_text LONGTEXT,
  meta JSON,
  UNIQUE KEY uniq_domain_fetched (domain_id, fetched_at),
  CONSTRAINT fk_snapshots_domain FOREIGN KEY (domain_id)
    REFERENCES domains(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- typosquats
CREATE TABLE IF NOT EXISTS typosquats (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  seed_domain_id BIGINT NOT NULL,
  squatted_domain VARCHAR(255) NOT NULL,
  generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  is_new BOOLEAN DEFAULT TRUE,
  resolved_ip VARCHAR(45) NULL,
  live BOOLEAN DEFAULT FALSE,
  last_check DATETIME NULL,
  INDEX(squatted_domain),
  CONSTRAINT fk_ts_seed FOREIGN KEY (seed_domain_id) REFERENCES domains(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- scan_queue
CREATE TABLE IF NOT EXISTS scan_queue (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  domain_id BIGINT,
  snapshot_id BIGINT,
  typosquat_id BIGINT,
  priority TINYINT DEFAULT 5,
  status ENUM('pending','running','done','error') DEFAULT 'pending',
  queued_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  started_at DATETIME NULL,
  finished_at DATETIME NULL,
  attempts TINYINT DEFAULT 0,
  INDEX(status),
  INDEX(priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- users (optional)
CREATE TABLE IF NOT EXISTS users (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(128) UNIQUE,
  password_hash VARCHAR(256),
  role ENUM('admin','analyst') DEFAULT 'analyst',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SET FOREIGN_KEY_CHECKS=1;


