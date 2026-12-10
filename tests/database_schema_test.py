from sqlalchemy import create_engine, inspect, text
from pgvector.sqlalchemy import VECTOR
from dotenv import load_dotenv
import os
import pytest

load_dotenv()

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_name = os.getenv("POSTGRES_DB")
db_host = os.getenv("POSTGRES_HOST", "127.0.0.1")
db_port = os.getenv("POSTGRES_PORT", 5432)

db_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

print(f"Connecting to database at {db_url}")

@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(db_url)
    yield engine

    engine.dispose()

def test_pgvector_extenstion_installed(db_engine):
    with db_engine.connect() as conn:
        with conn.begin():
            result = conn.execute(text("SELECT extversion FROM pg_extension WHERE extname = 'vector';"))
            extension_version = result.scalar()
            assert extension_version is not None, "pgvector extension is not installed in the database."

def test_table_exists(db_engine):
    inspector = inspect(db_engine)
    tables = inspector.get_table_names()
    assert "documents" in tables, "Table 'documents' does not exist in the database"
    assert "large_context" in tables, "Table 'large_context' does not exist in the database"
    assert "small_context" in tables, "Table 'small_context' does not exist in the database"

def test_embedding_column_exists(db_engine):

    db_engine.dialect.ischema_names["VECTOR"] = VECTOR
    inspector = inspect(db_engine)
    columns = inspector.get_columns("small_context")
    embedding_column = next((col for col in columns if col["name"] == "embedding"), None)
    assert embedding_column is not None, "Column 'embedding' does not exist in the 'small_context' table"
    column_type = str(embedding_column["type"])
    assert "VECTOR" in column_type.upper(), f"Column 'embedding' is not of type VECTOR, found {column_type} instead"

def test_search_vector_column_exists(db_engine):
    inspector = inspect(db_engine)
    columns = inspector.get_columns("small_context")
    search_vector_column = next((col for col in columns if col["name"] == "search_vector"), None)
    assert search_vector_column is not None, "Column 'search_vector' does not exist in the 'small_context' table"
    assert 'computed' in search_vector_column, "search_vector is NOT set to GENERATED ALWAYS AS!"

def test_indexes_exist(db_engine):
    inspector = inspect(db_engine)
    indexes = inspector.get_indexes("small_context")
    index_names = [index["name"] for index in indexes]
    assert "idx_small_context_embedding" in index_names, "Index HNSW does not exist on the 'small_context' table"
    assert "idx_small_context_search_vector" in index_names, "Index GIN does not exist on the 'small_context' table"