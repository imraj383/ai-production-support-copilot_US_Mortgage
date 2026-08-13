import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from ingestion.build_vector_db import  vector_db

import os
import requests
from dotenv import load_dotenv
load_dotenv(project_root / ".env")
SAIS_APP_URL = os.getenv("SAIS_APP_URL")
SAIS_TOKEN = os.getenv("SAIS_TOKEN")        
SAIS_MODEL = os.getenv("SAIS_MODEL", "gpt-4.1")

PROXY_HOST = os.getenv("PROXY_HOST")
PROXY_PORT = os.getenv("PROXY_PORT")
PROXY_ENABLED = os.getenv("PROXY_ENABLED", "false").lower() == "true"
SSL_VERIFY = os.getenv("SSL_VERIFY", "true").lower() == "true"
DEBUG_HTTP = os.getenv("DEBUG_HTTP", "false").lower() == "true"

input_text = input("Enter your query: ")
query = input_text.strip()

results = vector_db.similarity_search(
    query,
    k=4,
)

#Giving Top k results to the LLM for final answer
context = "\n\n".join([result.page_content for result in results])
print("Context for LLM:\n", context)


response = requests.post(
    f"{SAIS_APP_URL}/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {SAIS_TOKEN}",
        "Content-Type": "application/json",
        "ApplicationType": "BRProduct",
    },
    json={
        "model": SAIS_MODEL,
        "messages": [
            {"role": "system", "content": "You are an expert to answer any questions happily."},
            {"role": "user", "content": context + "\n\n" + query}
        ]
    },
    verify=SSL_VERIFY,
    proxies={
        "http": f"http://{PROXY_HOST}:{PROXY_PORT}" if PROXY_ENABLED else None,
        "https": f"http://{PROXY_HOST}:{PROXY_PORT}" if PROXY_ENABLED else None,
    }
)

print("Status:", response.status_code)
if response.status_code == 200:
    response_data = response.json()
    if "choices" in response_data and len(response_data["choices"]) > 0:
        answer = response_data["choices"][0]["message"]["content"]
        print("Answer:", answer)
    else:
        print("Error: No choices found in the response.")
else:
    print("Error: Request failed with status code", response.status_code)
