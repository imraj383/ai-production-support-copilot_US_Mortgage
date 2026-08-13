from pathlib import Path
from loader import load_documents

project_root = Path(__file__).resolve().parent.parent.parent
documents = load_documents(str(project_root / "data" / "documents"))

for i, doc in enumerate(documents[:5], start=1):

    print("\n" + "=" * 60)
    print(f"DOCUMENT {i}")
    print("=" * 60)

    print("Metadata:")
    print(doc.metadata)

    print("\nContent:")
    print(doc.page_content[:500])