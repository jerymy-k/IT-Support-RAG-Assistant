import json
import time
from pathlib import Path
from statistics import mean

from app.services.rag_service import generate_answer


questions = json.loads(
    Path("evaluation/questions.json").read_text(encoding="utf-8")
)

results = []

for item in questions:
    start = time.perf_counter()

    result = generate_answer(item["question"])

    duration = time.perf_counter() - start

    retrieved_pages = {
        source["page"] for source in result["sources"]
    }

    reference_hit = bool(
        retrieved_pages.intersection(item["reference_pages"])
    )

    results.append({
        **item,
        "answer": result["answer"],
        "sources": result["sources"],
        "reference_hit": reference_hit,
        "rejected": not result["sources"],
        "response_time": round(duration, 2)
    })

    print(f"Question {item['id']}: {duration:.2f}s")


technical = [r for r in results if r["answerable"]]
unrelated = [r for r in results if not r["answerable"]]

hit_rate = sum(r["reference_hit"] for r in technical) / len(technical)
rejection_rate = sum(r["rejected"] for r in unrelated) / len(unrelated)

print(f"Retrieval Hit Rate: {hit_rate:.2%}")
print(f"Out-of-domain Rejection Rate: {rejection_rate:.2%}")
print(f"Average Response Time: {mean(r['response_time'] for r in results):.2f}s")

Path("reports/rag_evaluation.json").write_text(
    json.dumps(results, indent=4, ensure_ascii=False),
    encoding="utf-8"
)