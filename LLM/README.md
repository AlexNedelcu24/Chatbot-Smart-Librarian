# 📚 Smart Librarian (RAG + Images + TTS)

Smart Librarian is an assistant that recommends exactly one book based on the user’s interests.  
It uses **OpenAI** for LLM, **ChromaDB** for semantic search, generates a **representative image**,  
and offers **audio playback (TTS)** of the recommendation + summary.

---

## 🔧 Project Structure (based on your folder tree)
```
LLM/
├─ .venv/                         # optional (virtual environment)
├─ agents/
│  ├─ __init__.py
│  └─ chatbot.py                  # BookChatbot logic (RAG + tools + images + TTS)
├─ chroma/                        # vector DB persistence (ChromaDB)
│  └─ chroma.sqlite3              # created at ingestion
├─ data/
│  └─ book_summaries.jsonl        # your dataset
├─ rag/
│  ├─ ingest.py                   # loads dataset into ChromaDB
│  └─ retriever.py                # semantic search
├─ services/
│  ├─ __init__.py
│  └─ openai_client.py            # OpenAI Chat API wrapper
├─ tools/
│  ├─ __init__.py
│  └─ summary_tool.py             # static summaries for tool-calling
├─ config.py                      # settings (reads system env vars via os.getenv)
├─ streamlit_app.py               # Streamlit UI
├─ requirements.txt
└─ README.md
```

---

## 🖥️ Requirements
- Python **3.9+** (preferably 3.11/3.12).  
- OpenAI API key set as a **system environment variable**: `OPENAI_API_KEY`.

### Setting the key as a system environment variable (Windows)
- **GUI**: *Start* → “Edit the system environment variables” → **Environment Variables…** → under **User variables** → **New…**  
  Name: `OPENAI_API_KEY`  •  Value: `sk-...`  → **OK**. **Restart your terminal/IDE**.  
- **PowerShell (current user)**:
  ```powershell
  setx OPENAI_API_KEY "sk-..."
  # then close and reopen PowerShell / IDE
  ```
- **Verify**:
  ```powershell
  echo $env:OPENAI_API_KEY
  ```
  In CMD: `echo %OPENAI_API_KEY%`

> `config.py` uses `os.getenv("OPENAI_API_KEY")`, so having it as a **system environment variable** is enough.  
> In PyCharm/VS Code, ensure your Run Configuration inherits environment variables.

---

## ▶️ Installation & Run

1) (Optional) Create and activate a venv
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies
```powershell
pip install -r requirements.txt
```

3) **Ingest** the dataset into ChromaDB (from project root)
```powershell
python rag/ingest.py
```
This will create/update the `chroma/` folder (see `chroma.sqlite3`).

4) Launch the Streamlit app
```powershell
streamlit run streamlit_app.py
```

---

## 🧠 How it Works
1. **RAG**: queries `chroma/` for relevant books (OpenAI embeddings).  
2. **Recommends 1 title** (no hallucinations; grounded in RAG context).  
3. Calls `get_summary_by_title` and displays **Full Summary**.  
4. Generates a **book illustration** with `gpt-image-1` (PNG Base64 → bytes).  
5. Provides a **🔊 Listen button** for **TTS** using `gpt-4o-mini-tts` (MP3).

---

## 🎛️ Filters and Themes
The sidebar list of themes is built from the dataset (`data/book_summaries.jsonl`).  
You can add new books/themes, then re-run `python rag/ingest.py`.

Example entry in dataset:
```json
{
  "id": "bk_1984",
  "title": "1984",
  "author": "George Orwell",
  "summary": "A dystopian society ruled by a totalitarian regime...",
  "themes": ["totalitarianism", "surveillance", "freedom vs control", "truth"],
  "year": 1949
}
```

---

## 🔈 Implementation Details (short)
- **`agents/chatbot.py`**
  - Simple moderation (prompt to `gpt-4.1-nano` → returns yes/no).
  - Determines title, fetches `get_summary_by_title`, **generates image** (PNG) and **synthesizes audio** when requested.
- **`streamlit_app.py`**
  - Chat UI, theme filters, displays images with `use_container_width=True`, buttons “Listen”.
- **`tools/summary_tool.py`**
  - Static deterministic summaries (tool-calling) for known titles.
- **`rag/retriever.py`**
  - Semantic retrieval with embeddings; optional theme filtering.

---

## 🧪 Quick Test
After starting the app, ask:
> `I want a sci-fi book set in the desert`  
It should recommend **Dune**, display the **Full Summary** and a **representative image**; you can press **🔊 Listen** for audio.

---

## 📌 Models & Config
- Chat: `gpt-4.1-nano` (default), selectable in sidebar.  
- Embeddings: `text-embedding-3-small`.  
- Images: `gpt-image-1` (`1024x1024`).  
- TTS: `gpt-4o-mini-tts` (`response_format="mp3"`).

---

## 🔐 Security Notes
- The offensive-language filter does not store bad word lists.  
- API key is kept as a **system environment variable**; never commit it to source control.
