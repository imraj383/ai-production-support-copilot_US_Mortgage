import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from ingestion.build_vector_db import vector_db
from generation.llm import generate_answer

input_text = input("Enter your query: ")
query = input_text.strip()

results = vector_db.similarity_search(
    query,
    k=4,
)

context = "\n\n".join([result.page_content for result in results])
print("Context for LLM:\n", context)

answer = generate_answer(context, query)
print("Answer:", answer)
