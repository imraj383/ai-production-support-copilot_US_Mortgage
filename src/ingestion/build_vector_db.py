import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.embeddings import Embeddings

import sys

project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(project_root / ".env")
sys.path.insert(0, str(project_root / "src" / "ingestion"))

from loader import load_documents
from splitter import split_documents
from vectorstore import create_vector_store

class SAISEmbeddings(Embeddings):
    """Custom embeddings class for SAIS gateway that returns non-standard response."""

    def __init__(self, model: str, api_url: str, api_key: str):
        self.model = model
        self.api_url = api_url
        self.api_key = api_key

    def _call_api(self, texts: list[str]) -> list[list[float]]:
        response = requests.post(
            f"{self.api_url}/v1/embeddings",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "ApplicationType": "BRProduct",
            },
            json={"model": self.model, "input": texts},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        # Handle both standard and SAIS-wrapped response formats
        if "data" in data and data["data"]:
            return [item["embedding"] for item in data["data"]]
        elif "result" in data and "data" in data["result"]:
            return [item["embedding"] for item in data["result"]["data"]]
        else:
            raise ValueError(f"Unexpected embedding response format: {list(data.keys())}")

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._call_api(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._call_api([text])[0]


# --------------------------------------------------
# 1. Load documents
# --------------------------------------------------

documents = load_documents(
    "data/documents"
)

print(
    f"Documents loaded: {len(documents)}"
)


# --------------------------------------------------
# 2. Split documents
# --------------------------------------------------

chunks = split_documents(
    documents,
    chunk_size=800,
    chunk_overlap=100,
)

print(
    f"Chunks created: {len(chunks)}"
)


# --------------------------------------------------
# 3. Create embedding engine
# --------------------------------------------------

SAIS_TOKEN = os.getenv("SAIS_TOKEN")
SAIS_APP_URL = os.getenv("SAIS_APP_URL")

embeddings_engine = SAISEmbeddings(
    model="text-embedding-3-small",
    api_url=SAIS_APP_URL,
    api_key=SAIS_TOKEN,
)


# --------------------------------------------------
# 4. Create ChromaDB
# --------------------------------------------------

vector_db = create_vector_store(
    documents=chunks,
    embedding_function=embeddings_engine,
    persist_directory="./chroma_db",
)


print(
    "\nSuccessfully injected chunks into Chroma!"
)

query = "How Electronic Pool Notification works?"

results = vector_db.similarity_search(
    query,
    k=4,
)

for i, doc in enumerate(results, start=1):

    print("\n" + "=" * 80)
    print(f"RESULT {i}")
    print("=" * 80)

    print("Source:")
    print(doc.metadata.get("source"))

    print("\nContent:")
    print(doc.page_content)