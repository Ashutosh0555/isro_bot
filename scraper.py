# %%
import pandas as pd
import requests
from bs4 import BeautifulSoup as bs
from sentence_transformers import SentenceTransformer
import json

def get_data():
    with open("chunks.json", "r", encoding="utf-8") as f:
        chunks = json.load(f)
    combined = [c["text"] for c in chunks]
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(combined)
    return combined, embeddings, model




