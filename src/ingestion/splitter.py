from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents, chunk_size=800, chunk_overlap=100):
    """
    Split LangChain documents into smaller chunks.

    Args:
        documents: List of LangChain Document objects.
        chunk_size: Maximum size of each chunk.
        chunk_overlap: Number of overlapping characters.
    
    Returns:
        List of chunked Document objects.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = splitter.split_documents(documents)

    # Add chunk IDs based on document_id
    for idx, chunk in enumerate(chunks):
        document_id = chunk.metadata.get("document_id", "unknown")
        chunk.metadata["chunk_id"] = f"{document_id}_{idx:03d}"

    return chunks