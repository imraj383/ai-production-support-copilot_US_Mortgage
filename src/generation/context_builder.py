def build_context(documents):

    context_parts = []

    citations = []

    for index, doc in enumerate(
        documents,
        start=1
    ):

        source = doc.metadata.get(
            "file_name",
            doc.metadata.get(
                "source",
                "Unknown"
            )
        )

        chunk_id = doc.metadata.get(
            "chunk_id",
            f"chunk_{index}"
        )

        context_parts.append(
            f"""
SOURCE [{index}]
File: {source}
Chunk: {chunk_id}

Content:
{doc.page_content}
"""
        )

        citations.append({

            "citation_id": index,

            "source": source,

            "chunk_id": chunk_id
        })


    context = "\n\n".join(
        context_parts
    )


    return context, citations