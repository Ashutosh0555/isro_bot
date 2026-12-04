# ISRO MOSDAC Chatbot

I built this chatbot to answer questions about ISRO satellite missions and the data products on MOSDAC (ISRO's meteorological and oceanographic data portal). You ask a question in plain English, it finds the most relevant passages from MOSDAC's public pages, and a small language model that runs on my own laptop writes the answer from those passages.

This is a student project and is not affiliated with ISRO or MOSDAC. All content comes from publicly available MOSDAC pages.

**Live demo:** https://isrobot-a2wxmqyykwsfzcrpq7zqjk.streamlit.app (search-only mode, see below)

## What it does

- Answers questions about missions like INSAT-3D, SCATSAT-1 and OCEANSAT-3, about open data products, and about the MOSDAC FAQ
- Uses retrieval-augmented generation (RAG), so the model answers only from the passages it was given instead of making things up
- Shows the source passages and similarity scores under each answer
- Says "I couldn't find anything relevant" when a question doesn't match the data, instead of guessing
- Streams the answer word by word, so it feels responsive even on a CPU

## Two ways to run it

- **Public demo (search-only):** the hosted site runs on a free CPU server, which is too small for a language model. It shows the closest MOSDAC passages for your question, ranked by similarity.
- **Full version (RAG):** on my own machine, a local Llama 3.2 model (through Ollama) writes the answer from those passages and streams it. I use this version for demos.

The retrieval code is the same in both. The app checks whether a language model is configured, and falls back to search-only if not.

## How well does it work?

I wrote 30 test questions (25 about the data, 5 off-topic) and checked whether the right passage shows up in the top results. Run `python evaluate.py` to reproduce.

- The right passage is the first result for 76% of questions and in the top 3 for 96%.
- With the similarity threshold at 0.30, it answered all 25 real questions and refused all 5 off-topic ones. That is a small test set, so treat it as a rough guide.
- Search takes about 30 ms per question on my laptop.

What helped: removing duplicate passages and contact details from the scraped data, and giving a small score boost to passages whose title is named in the question (this fixed mix-ups like Oceansat-2 versus Oceansat-3). My first data-cleaning rule was too aggressive and made results worse, so I loosened it and re-measured.

What still fails: a question about which satellite works alongside SARAL/AltiKa, because that fact sits in a passage that loses to similar SARAL passages.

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
- `api.py`: a FastAPI backend with one `/ask` endpoint (retrieval plus Llama)
- `evaluate.py`, `eval_set.json`: the test questions and the script that measures retrieval

## Things I changed from last version

- My first version used only 28 hand-scraped paragraphs, so many questions had no answer. Scraping all the mission and product pages was the biggest improvement.
- About half of my first full scrape was website menu text repeated on every page. Filtering it out cleaned the search results.
- The small 1B and 3B models sometimes mix up related ideas, such as an instrument and the quantity it measures. A bigger model would likely help.
- On my CPU-only laptop, a model answer takes a few seconds, which is why I stream the output.

## How well does it work?

I wrote 30 test questions (25 about the data, 5 off-topic) and checked whether the right passage shows up in the top results. Run `python evaluate.py` to reproduce.

- The right passage is the first result for 76% of questions and in the top 3 for 96%.
- With the similarity threshold at 0.30, it answered all 25 real questions and refused all 5 off-topic ones. That is a small test set, so treat it as a rough guide.
- Search takes about 30 ms per question on my laptop.

What helped: removing duplicate passages and contact details, and giving a small score boost to passages whose title is named in the question (this fixed mix-ups like Oceansat-2 versus Oceansat-3). My first data-cleaning rule was too aggressive and made results worse, so I loosened it and re-measured.

What still fails: a question about which satellite works alongside SARAL/AltiKa.

## Next Steps

- Add a Dockerfile
- Stream answers from the API
- Try hybrid search (keyword plus embeddings) and reranking
- Run the model on a GPU server for faster answers