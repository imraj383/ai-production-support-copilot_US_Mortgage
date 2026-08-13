from loader import load_documents
from splitter import split_documents

documents = load_documents("data/documents")
print(f"\nTotal documents loaded: {len(documents)}")

chunks = split_documents(documents, chunk_size=800, chunk_overlap=100)
print(f"\nTotal chunks created: {len(chunks)}")

for i, chunk in enumerate(chunks[:5], start=1):

    print("\n" + "=" * 80)
    print(f"CHUNK {i}")
    print("=" * 80)

    print("Metadata:")
    print(chunk.metadata)

    print("\nContent:")
    print(chunk.page_content)

    print(f"\nCharacters: {len(chunk.page_content)}")