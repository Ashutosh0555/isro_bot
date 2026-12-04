import json
import time

from chat_mind import find_similar_paragraphs
from scraper import get_data

ls, embeddings, model = get_data()


def search(q, k=3, threshold=0.0):
    res = find_similar_paragraphs(q, ls, embeddings, model,
                                  top_k=k, threshold=threshold)
    return [(para, float(score)) for score, para in res]


data = json.load(open("eval_set.json", encoding="utf-8"))
answerable = [d for d in data if d["expected_keyword"]]
offtopic = [d for d in data if not d["expected_keyword"]]

top1 = top3 = 0
lat = []
failed = []
for d in answerable:
    t = time.time()
    res = search(d["question"], 3, 0.0)
    lat.append(time.time() - t)
    kw = d["expected_keyword"].lower()
    texts = [p.lower() for p, _ in res]
    if texts and kw in texts[0]:
        top1 += 1
    if any(kw in x for x in texts):
        top3 += 1
    else:
        failed.append(d["question"])

n = len(answerable)
print(f"Answerable: {n}   Top-1: {top1 / n:.0%}   Top-3: {top3 / n:.0%}")
print(f"Retrieval latency: {sum(lat) / n * 1000:.0f} ms per question")
print("Failed:", failed)

print("\nthreshold | answered | off-topic rejected")
for th in [0.2, 0.3, 0.35, 0.4, 0.5, 0.6]:
    answered = sum(1 for d in answerable if search(d["question"], 3, th))
    rejected = sum(1 for d in offtopic if not search(d["question"], 3, th))
    print(f"{th:.2f}      | {answered / n:.0%}      | {rejected / max(len(offtopic), 1):.0%}")