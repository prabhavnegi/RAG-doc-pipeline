import os
import hashlib
from sqlalchemy import create_engine, text
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
file_directory = "data/bronze"

db_user = os.getenv("POSTGRES_USER")
db_password = os.getenv("POSTGRES_PASSWORD")
db_name = os.getenv("POSTGRES_DB")
db_host = os.getenv("POSTGRES_HOST", "127.0.0.1")
db_port = os.getenv("POSTGRES_PORT", 5432)

db_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


def get_files(file_directory: str) -> list[Path]:
    base_path = Path(file_directory)
    files = [f for f in base_path.rglob("*") if f.is_file() and f.suffix in [".html"]]
    print(f"Found {len(files)} files in {file_directory}")

    return sorted(files)

def compute_file_hash(file_path: Path) -> str:
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as f:
        for chunks in iter(lambda: f.read(8192), b""):
            sha256_hash.update(chunks)    
    return sha256_hash.hexdigest()

def check_hash(hash: list[str]) -> list:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        with conn.begin():
            result = conn.execute(text("SELECT count(*) From documents WHERE doc_hash = ANY(:hashes)"), {"hashes": hash})
            row = result.fetchall()
        
    return [row[0] for row in row]

def classify_files():
    new_files_metadata = []
    files = get_files(file_directory)
    file_hash_map = {path: compute_file_hash(path) for path in files}
    existing_hashes = check_hash(list(file_hash_map.values()))
    for path, file_hash in file_hash_map.items():
        if file_hash in existing_hashes:
            print(f"File {path} already exists in the database. Skipping.")
        else:
            new_files_metadata.append({"file_name": path.name, "file_path": path, "doc_hash": file_hash})

    return new_files_metadata

if __name__ == "__main__":
    new_files_metadata = classify_files()
    print(f"Found {len(new_files_metadata)} new files to process.")
    print (f"New files metadata: {new_files_metadata}")