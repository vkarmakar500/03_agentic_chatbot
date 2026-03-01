-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Prototype Table structures
CREATE TABLE lending_portfolio (
    id UUID PRIMARY KEY,
    customer_id UUID,
    loan_amount NUMERIC,
    status TEXT
);

CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY,
    content TEXT,
    embedding VECTOR(1536)
);
