from fastapi import FastAPI
from pydantic import BaseModel

from chat_mind import find_similar_paragraphs
from rag import generate_answer
from scraper import get_data

app = FastAPI()

# load the data and the embedding model once, when the server starts
ls, embeddings, model = get_data()


from pydantic import BaseModel, Field

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)

@app.post("/ask")
def ask(q: Question):
    results = find_similar_paragraphs(q.question, ls, embeddings, model,
                                      top_k=3, threshold=0.30)
    if not results:
        return {"answer": "I couldn't find anything relevant.", "sources": []}

    passages = [text for score, text in results]
    answer = generate_answer(q.question, passages)
    return {"answer": answer, "sources": passages}