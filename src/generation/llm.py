import os
import requests
from dotenv import load_dotenv
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(project_root / ".env")

SAIS_APP_URL = os.getenv("SAIS_APP_URL")
SAIS_TOKEN = os.getenv("SAIS_TOKEN")
SAIS_MODEL = os.getenv("SAIS_MODEL", "gpt-4.1")

PROXY_HOST = os.getenv("PROXY_HOST")
PROXY_PORT = os.getenv("PROXY_PORT")
PROXY_ENABLED = os.getenv("PROXY_ENABLED", "false").lower() == "true"
SSL_VERIFY = os.getenv("SSL_VERIFY", "true").lower() == "true"


SYSTEM_INSTRUCTIONS = """
You are an AI technical support assistant.

Answer the user's question using ONLY the provided
knowledge base context.

Rules:

1. Use only information provided in the context.
2. Do not invent technical details.
3. Do not invent commands, error codes, configurations,
   or troubleshooting steps.
4. If the answer cannot be determined from the context,
   clearly state that the information is not available
   in the knowledge base.
5. Provide a concise but technically useful answer.
6. Every factual claim based on the knowledge base MUST
   include a citation.
7. Use the citation format [1], [2], [3], etc.
8. Only cite sources that actually support the claim.
9. Do not create citation numbers that do not exist.
10. Do not cite irrelevant documents.
11. Preserve technical identifiers exactly.
"""

def generate_answer(context: str, query: str) -> str:
    response = requests.post(
        #f"{SAIS_APP_URL}/v1/chat/completions",
        f"{SAIS_APP_URL}/v1/responses",
        headers={
            "Authorization": f"Bearer {SAIS_TOKEN}",
            "Content-Type": "application/json",
            "ApplicationType": "BRProduct",
        },
        json={
            "model": SAIS_MODEL,
            "instructions": SYSTEM_INSTRUCTIONS,
            "input": context + "\n\n" + query,
        },
        verify=SSL_VERIFY,
        proxies={
            "http": f"http://{PROXY_HOST}:{PROXY_PORT}" if PROXY_ENABLED else None,
            "https": f"http://{PROXY_HOST}:{PROXY_PORT}" if PROXY_ENABLED else None,
        }
    )

    import json
    print("Status:", response.status_code)
    #print("Headers:", dict(response.headers))
    #print("Raw Body:", response.text)
    # try:
    #     print("Formatted JSON:", json.dumps(response.json(), indent=2))
    # except requests.exceptions.JSONDecodeError:
    #     print("Response is not valid JSON")

    # if response.status_code == 200:
    #     response_data = response.json()
    #     if "choices" in response_data and len(response_data["choices"]) > 0:
    #         return response_data["choices"][0]["message"]["content"]
    #     else:
    #         return "Error: No choices found in the response."
    # else:
    #     return f"Error: Request failed with status code {response.status_code}"
    if response.status_code == 200:
        response_data = response.json()
        try:
            outputs = response_data["body"]["output"]
            texts = []
            for item in outputs:
                if item.get("type") == "message":
                    for content in item.get("content", []):
                        if content.get("type") == "output_text":
                            texts.append(content.get("text", ""))
            if texts:
                return "\n".join(texts)
            return "Error: No output text found in the response."
        except KeyError:
            return "Error: Unexpected response format."
    else:
        return f"Error: Request failed with status code {response.status_code}"