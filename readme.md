# Smart Librarian

Smart Librarian is a small full-stack project that combines a Python backend with a React frontend to create an interactive book recommendation assistant.
It demonstrates how to use a retrieval-augmented generation (RAG) flow with a language model, a vector database (Chroma), and a tool for providing full book summaries.

---

## Features

* Search through a collection of book summaries using embeddings and semantic similarity.
* Recommend a single book based on user queries.
* Call a separate tool (`get_summary_by_title`) to display the full summary of the chosen title.
* Web interface built with React and Vite, styled as a simple chat.
* Optional extras: language filter, text-to-speech, speech-to-text, or image generation (can be added later).

---

## Project Structure

```
smart_librarian/
  app/                 # FastAPI app, orchestrator, tools
  rag/                 # RAG components: index builder, retriever
  data/                # JSON dataset with book summaries
  ui/                  # React + Vite frontend
  .env                 # environment variables for backend
  requirements.txt     # Python dependencies
```

---

## Prerequisites

* Python 3.11+
* Node.js 18+
* An OpenAI API key

---

## Backend Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate   # Windows
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set your API key:

   ```
   OPENAI_API_KEY=sk-xxxx
   EMBED_MODEL=text-embedding-3-small
   CHAT_MODEL=gpt-4o-mini
   CHROMA_DIR=.chroma
   ```

4. Build the index from the dataset:

   ```bash
   python rag/build_index.py
   ```

5. Run the API server:

   ```bash
   python -m uvicorn app.app:app --reload --port 8000
   ```

   The server will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000).
   You can test the health endpoint at `/health`.

---

## Frontend Setup

1. Navigate to the `ui` folder:

   ```bash
   cd ui
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Development server:

   ```bash
   npm run dev
   ```

   The frontend will run on [http://127.0.0.1:5173](http://127.0.0.1:5173).

4. By default, the frontend calls the backend at `http://127.0.0.1:8000/api/recommend`.
   You can configure this either by:

   * Adding a `.env` file in `ui/` with
     `VITE_API_BASE=http://127.0.0.1:8000`
   * Or by using the proxy setting in `vite.config.js`.

---

## Usage

* Open the frontend in your browser.
* Type a request such as:

  * `I want a book about friendship and magic`
  * `something about freedom and control`
  * `classic science fiction`

The chat interface will show the assistant’s recommendation, the recommended title, and the complete summary pulled via the tool.

---

## Notes

* At least 10 books should be included in `data/book_summaries.json`. Each entry needs a title, a short summary, and themes. Optionally add a `full_summary` field for detailed content.
* ChromaDB is used as the vector database; embeddings are generated with the OpenAI embeddings API.
* The function calling mechanism ensures the model explicitly triggers `get_summary_by_title` for detailed information.
* In development, keep backend and frontend running in separate terminals.