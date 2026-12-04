import json

chunks = [c["text"] for c in json.load(open("chunks.json", encoding="utf-8"))]
for d in json.load(open("eval_set.json", encoding="utf-8")):
    kw = d["expected_keyword"]
    if kw:
        n = sum(1 for t in chunks if kw.lower() in t.lower())
        flag = "  <-- NOT FOUND" if n == 0 else ("  <-- too common" if n > 3 else "")
        print(f"{n:2d} chunks  {kw}{flag}")