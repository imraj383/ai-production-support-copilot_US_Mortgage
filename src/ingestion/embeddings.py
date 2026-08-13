from openai import OpenAI


def create_embedding_client(
    api_key: str,
    base_url: str,
    application_type: str = "BRProduct",
):
    """
    Create an OpenAI-compatible client for the SAIS gateway.
    """

    client = OpenAI(
        api_key=api_key,
        base_url=f"{base_url}/v1",
        default_headers={
            "ApplicationType": application_type
        },
    )

    return client

def generate_embeddings(
    client,
    texts: list[str],
    model: str = "text-embedding-3-small",
):
    """
    Generate embeddings for a list of text chunks.
    """

    response = client.embeddings.create(
        model=model,
        input=texts,
        encoding_format="float",
    )

    return response