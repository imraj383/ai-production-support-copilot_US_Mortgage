import os
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(project_root / ".env")

SAIS_TOKEN = os.getenv("SAIS_TOKEN")
SAIS_APP_URL = os.getenv("SAIS_APP_URL")


from loader import load_documents
from splitter import split_documents
from embeddings import (
    create_embedding_client,
    generate_embeddings,
)


# --------------------------------------------------
# 1. Load documents
# --------------------------------------------------

documents = load_documents("data/documents")

print(f"Documents loaded: {len(documents)}")


# --------------------------------------------------
# 2. Split documents
# --------------------------------------------------

chunks = split_documents(
    documents,
    chunk_size=800,
    chunk_overlap=100,
)

print(f"Chunks created: {len(chunks)}")


# --------------------------------------------------
# 3. Extract text from chunks
# --------------------------------------------------

texts = [
    chunk.page_content
    for chunk in chunks
]


# --------------------------------------------------
# 4. Create SAIS/OpenAI client
# --------------------------------------------------

SAIS_TOKEN = os.getenv("SAIS_TOKEN")
SAIS_APP_URL = os.getenv("SAIS_APP_URL")

client = create_embedding_client(
    api_key=SAIS_TOKEN,
    base_url=SAIS_APP_URL,
)


# --------------------------------------------------
# 5. Generate embeddings
# --------------------------------------------------

embedding_response = generate_embeddings(
    client=client,
    texts=texts,
)


# --------------------------------------------------
# 6. Inspect response
# --------------------------------------------------

if hasattr(embedding_response, 'result') and embedding_response.result is not None:
    embedding_data = embedding_response.result.get('data', [])

    if embedding_data:
        print(f"\nEmbeddings generated: {len(embedding_data)}")

        for idx, item in enumerate(embedding_data[:5]):
            embedding_vector = item.get('embedding')
            print(
                f"Chunk {idx + 1} "
                f"Vector Length: {len(embedding_vector)} "
                f"First 3 dimensions: {embedding_vector[:3]}"
            )
    else:
        print("Error: 'data' array inside response.result is missing or empty.")
else:
    print("Error: The response object did not contain a custom 'result' block.")