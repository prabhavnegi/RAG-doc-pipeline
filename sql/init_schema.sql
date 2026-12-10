CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doc_name VARCHAR(255) NOT NULL,
    doc_hash VARCHAR(64) NOT NULL UNIQUE,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    pipeline_id VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS large_context (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doc_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    page_number INT NOT NULL,
    content TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS small_context (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parent_id UUID REFERENCES large_context(id) ON DELETE CASCADE,
    page_number INT NOT NULL,
    content TEXT NOT NULL,
    prepend_content TEXT NOT NULL,
    embedding VECTOR(1536),
    search_vector TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);


CREATE INDEX IF NOT EXISTS idx_small_context_embedding ON small_context USING hnsw(embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_small_context_search_vector ON small_context USING gin(search_vector);