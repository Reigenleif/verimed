-- VeriMed PostgreSQL Schema
-- Run this file to initialize a PostgreSQL database for VeriMed

CREATE TABLE IF NOT EXISTS analysis_records (
    id SERIAL PRIMARY KEY,
    document_name VARCHAR(255) NOT NULL,
    document_type VARCHAR(32) NOT NULL,
    document_text TEXT NOT NULL,
    summary TEXT NOT NULL,
    confidence_score FLOAT NOT NULL,
    claims_json TEXT NOT NULL,
    risk_notes_json TEXT NOT NULL,
    sources_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX idx_analysis_created_at ON analysis_records(created_at DESC);
CREATE INDEX idx_analysis_document_name ON analysis_records(document_name);
