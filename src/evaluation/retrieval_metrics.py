def hit_rate(
    retrieved_documents,
    expected_sources
):

    retrieved_sources = set()

    for doc in retrieved_documents:

        source = doc.metadata.get(
            "file_name",
            doc.metadata.get(
                "source",
                ""
            )
        )

        retrieved_sources.add(
            source
        )

    for expected in expected_sources:

        if expected in retrieved_sources:
            return 1

    return 0

def recall_at_k(
    retrieved_documents,
    expected_sources
):

    retrieved_sources = set()

    for doc in retrieved_documents:

        source = doc.metadata.get(
            "file_name",
            doc.metadata.get(
                "source",
                ""
            )
        )

        retrieved_sources.add(
            source
        )

    if not expected_sources:
        return 0

    matches = (
        retrieved_sources
        .intersection(
            set(expected_sources)
        )
    )

    return (
        len(matches)
        /
        len(expected_sources)
    )

def reciprocal_rank(
    retrieved_documents,
    expected_sources
):

    expected_sources = set(
        expected_sources
    )

    for rank, doc in enumerate(
        retrieved_documents,
        start=1
    ):

        source = doc.metadata.get(
            "file_name",
            doc.metadata.get(
                "source",
                ""
            )
        )

        if source in expected_sources:

            return 1 / rank

    return 0

