# NutriChat-RAG — Restaurant Nutrition Assistant

A minimal Retrieval-Augmented Generation (RAG) pipeline that turns restaurant menu nutrition data into a conversational assistant. It pulls restaurant documents from MongoDB, embeds them into a local Chroma vector store, and serves answers through a Gradio chat UI backed by an OpenAI chat model.

## How it works

The project is split into three small, independent scripts so each stage of the RAG pipeline can be run on its own.

1. **Ingest — `fetch_restaurants_to_md.py`**
   Connects to a local MongoDB (`menufit.restaurants`), reads a small set of restaurant documents (name, country, aliases, compact nutrition data), and writes one Markdown file per restaurant into `knowledge-base/`. This is the raw knowledge source.

2. **Index — `embedding.py`**
   - Loads every `*.md` file under `knowledge-base/` with LangChain's `TextLoader`.
   - Tags each document with a `doc_type` (the restaurant name) for filtering and visualization.
   - Splits documents into overlapping chunks (`chunk_size=1000`, `chunk_overlap=200`) using `RecursiveCharacterTextSplitter`.
   - Embeds the chunks with OpenAI's `text-embedding-3-large` (HuggingFace `all-MiniLM-L6-v2` is available as a free alternative — just swap the commented line).
   - Persists the vectors in a local Chroma store at `vector_db/`.
   - Also reduces the embeddings to 2D with t-SNE and plots them with Plotly so you can visually confirm that chunks from the same restaurant cluster together.

3. **Retrieve & Chat — `retrieval.py`**
   - Re-opens the persisted Chroma store as a retriever.
   - For each user question, retrieves the most relevant chunks, stuffs them into a system prompt as context, and asks `gpt-4.1-nano` to answer.
   - Exposes the loop through a `gradio.ChatInterface` so you can talk to your knowledge base in the browser.

```
MongoDB ──► fetch_restaurants_to_md.py ──► knowledge-base/*.md
                                                  │
                                                  ▼
                                          embedding.py ──► vector_db/ (Chroma)
                                                                │
                                                                ▼
                                                       retrieval.py ──► Gradio chat
```

## Use cases

- **Menu Q&A for diners** — "Which IHOP pancake has the fewest calories?", "Show me Taco Bell items under 500 kcal with at least 20g protein."
- **Nutrition coaching assistant** — Plug it into a coaching workflow to look up macros across multiple chains without flipping between PDFs.
- **Healthy-eating chatbot demo** — A self-contained example of a small, grounded chatbot that only answers from a curated knowledge base, reducing hallucination on factual nutrition data.
- **RAG learning sandbox** — A clean, ~150-line end-to-end RAG reference (ingestion → chunking → embeddings → vector store → retrieval → chat) you can fork to swap in your own documents, embedding model, or LLM.
- **Embedding-space visualization** — The t-SNE plot in `embedding.py` makes it easy to *see* whether your chunks cluster meaningfully by source, which is useful when tuning chunk size, overlap, or embedding model.
- **Hybrid menu + companion data** — The `knowledge-base/` folder is just Markdown, so you can drop in allergen guides, ingredient sourcing notes, or dietary policies alongside the auto-generated restaurant files and the chatbot will retrieve across all of it.

## Prerequisites

- Python environment with the packages used by the scripts: `langchain`, `langchain-openai`, `langchain-chroma`, `langchain-huggingface`, `langchain-community`, `langchain-text-splitters`, `chromadb`, `tiktoken`, `numpy`, `scikit-learn`, `plotly`, `gradio`, `pymongo`, `python-dotenv`.
- A running MongoDB at `mongodb://localhost:27017` with a `menufit.restaurants` collection (only required for the ingest step).
- A `.env` file in this folder with your OpenAI key:
  ```
  OPENAI_API_KEY=sk-...
  ```

## Run it

```bash
# 1. Pull restaurant docs from MongoDB into knowledge-base/
python fetch_restaurants_to_md.py

# 2. Build the Chroma vector store and view the t-SNE plot
python embedding.py

# 3. Launch the Gradio chat UI
python retrieval.py
```

After step 3, open the local URL Gradio prints in the terminal and start asking questions about the indexed restaurants.

## Layout

```
NutriChat-RAG/
├── fetch_restaurants_to_md.py   # MongoDB → Markdown ingestion
├── embedding.py                 # Chunk, embed, persist, visualize
├── retrieval.py                 # Retriever + LLM + Gradio chat
├── knowledge-base/              # Source Markdown documents
│   ├── IHOP.md
│   ├── Taco Bell.md
│   └── Texas Roadhouse.md
├── vector_db/                   # Persisted Chroma store (generated)
└── .env                         # OPENAI_API_KEY
```
