# ISRO MOSDAC Chatbot

I built this chatbot to answer questions about ISRO satellite missions and the data products on MOSDAC (ISRO's meteorological and oceanographic data portal). You ask a question in plain English, it finds the most relevant passages from MOSDAC's public pages, and a small language model that runs on my own laptop writes the answer from those passages.

This is a student project and is not affiliated with ISRO or MOSDAC. All content comes from publicly available MOSDAC pages.

**Live demo:** coming soon

## What it does

- Answers questions about missions like INSAT-3D, SCATSAT-1 and OCEANSAT-3, about open data products, and about the MOSDAC FAQ
- Uses retrieval-augmented generation (RAG), so the model answers only from the passages it was given instead of making things up
- Shows the source passages and similarity scores under each answer
- Says "I couldn't find anything relevant" when a question doesn't match the data, instead of guessing
- Streams the answer word by word, so it feels responsive even on a CPU

## How it works

1. **Collect:** `ingest.py` scrapes the public MOSDAC pages, strips out the navigation menus that repeat on every page, and splits the text into chunks of up to 700 characters. Each chunk starts with its mission or product name, so "INSAT-3D" and "INSAT-3DR" don't get mixed up.
2. **Search:** when you ask a question, `all-MiniLM-L6-v2` turns it into an embedding, and cosine similarity finds the closest chunks. If nothing scores above the threshold, the bot stops there.
3. **Answer:** the best chunks go into a prompt that tells the model to answer only from that context. Llama 3.2 runs locally through Ollama and streams the reply back into a Streamlit chat.

The model client speaks the OpenAI-compatible API, so the same code can talk to another hosted model by changing three environment variables.

## Tech used

Python, Streamlit, Sentence Transformers, scikit-learn, Ollama (Llama 3.2), BeautifulSoup and Requests.

## Run it yourself

```bash
git clone https://github.com/Ashutosh0555/isro_bot.git
cd isro_bot
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

With a local model (full RAG). Install [Ollama](https://ollama.com) first:

```bash
ollama pull llama3.2:1b

export LLM_BASE_URL="http://localhost:11434/v1"
export LLM_API_KEY="ollama"          # placeholder, Ollama ignores it
export LLM_MODEL="llama3.2:1b"

streamlit run main.py
```

Without a model, skip the `export` lines. The app then shows the best matching passages instead of a generated answer.

To rebuild the dataset from the website:

```bash
pip install requests beautifulsoup4
python ingest.py
```

## Files

- `main.py`: the Streamlit app
- `rag.py`: talks to the language model (prompt, streaming)
- `chat_mind.py`: embedding search and the similarity threshold
- `scraper.py`: loads `chunks.json` and builds the embeddings
- `ingest.py`: scrapes and cleans MOSDAC pages into `chunks.json`
- `chunks.json`: the cleaned data, with the source URL for each chunk

## Things I changed from last version

- My first version used only 28 hand-scraped paragraphs, so many questions had no answer. Scraping all the mission and product pages was the biggest improvement.
- About half of my first full scrape was website menu text repeated on every page. Filtering it out cleaned the search results.
- The small 1B and 3B models sometimes mix up related ideas, such as an instrument and the quantity it measures. A bigger model would likely help.
- On my CPU-only laptop, a model answer takes a few seconds, which is why I stream the output.

## Next steps

- Measure retrieval quality with a labelled question set and tune the similarity threshold from data
- Wrap the pipeline in a FastAPI service with input validation and tests
- Add a Dockerfile
- Try hybrid search (keyword plus embeddings) and reranking