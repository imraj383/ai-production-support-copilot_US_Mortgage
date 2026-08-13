from langchain_chroma import Chroma


def create_vector_store(
    documents,
    embedding_function,
    persist_directory="./chroma_db",
):
    """
    Create a persistent Chroma vector store
    from LangChain documents.
    """

    vector_db = Chroma.from_documents(
        documents=documents,
        embedding=embedding_function,
        persist_directory=persist_directory,
    )

    return vector_db