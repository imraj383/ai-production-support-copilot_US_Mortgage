from pathlib import Path

from langchain_community.document_loaders import TextLoader


def load_documents(directory: str):
    """
    Recursively load .md and .txt files from a directory.
    """

    documents = []

    root_path = Path(directory)

    if not root_path.exists():
        raise FileNotFoundError(
            f"Directory not found: {directory}"
        )

    for file_path in root_path.rglob("*"):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in {".md", ".txt"}:
            continue

        try:
            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )

            docs = loader.load()

            # Add metadata for filtering and citations
            category = file_path.parent.name
            document_id = file_path.stem
            for doc in docs:
                doc.metadata["file_name"] = file_path.name
                doc.metadata["file_type"] = file_path.suffix.lower()
                doc.metadata["source_path"] = str(file_path)
                doc.metadata["category"] = category
                doc.metadata["document_id"] = document_id

            documents.extend(docs)

            # Print raw data for the first loaded document
            if len(documents) == len(docs):
                print("\n" + "=" * 60)
                print("RAW FIRST DOCUMENT")
                print("=" * 60)
                print("METADATA:", documents[0].metadata)
                print("BODY:", documents[0].page_content[:1000])
                print("=" * 60 + "\n")

            print(f"✓ Loaded: {file_path}")

        except Exception as e:
            print(f"✗ Failed: {file_path}")
            print(f"  Error: {e}")

    print(f"\nTotal documents loaded: {len(documents)}")

    return documents