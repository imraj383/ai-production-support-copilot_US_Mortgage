def format_citation(doc, citation_number):

    source = doc.metadata.get(
        "file_name",
        doc.metadata.get(
            "source",
            "Unknown"
        )
    )

    chunk_id = doc.metadata.get(
        "chunk_id",
        "Unknown"
    )

    return (
        f"[{citation_number}] "
        f"{source} "
        f"(chunk: {chunk_id})"
    )