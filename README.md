# 🤖 AI Resume Interviewer & Q&A Assistant (RAG + Google Gemini)

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B.svg)](https://streamlit.io/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-8E75B2.svg)](https://aistudio.google.com/)
[![FAISS](https://img.shields.io/badge/Vector_Store-FAISS-green.svg)](https://github.com/facebookresearch/faiss)
[![RAG](https://img.shields.io/badge/Architecture-RAG-orange.svg)](https://github.com/Hari0-04/ai-chat)

An enterprise-grade, portfolio-ready **Retrieval-Augmented Generation (RAG)** application that transforms any candidate's resume PDF into an interactive, real-time **Technical Mock Interviewer & Grounded Document Q&A Assistant** powered by **Google Gemini AI** and **FAISS Vector Store**.

---

## 🌟 Key Features

* **📄 Intelligent PDF Parsing & Chunking:** Extracts text page-by-page from PDF resumes using `pypdf`, cleans whitespace artifacts, and creates semantically overlapping chunks with rich metadata (page numbers, source filenames, chunk IDs).
* **⚡ Vector Embeddings & Similarity Search:** Indexes document chunks into a high-performance **FAISS Vector Store** using dense embeddings and cosine similarity retrieval.
* **🎙️ Live Interactive Mock Interviewer:**
  * Gemini inspects the candidate's actual projects, technical stack, and claims in their resume.
  * Formulates 5 structured rounds of technical, architectural, and behavioral interview questions.
  * Evaluates candidate responses in real-time using the **STAR method** (Situation, Task, Action, Result).
  * Generates instant feedback: numerical score (/10), strengths, areas for improvement, and ideal 1% candidate strategy tips.
* **💬 Grounded Document Q&A (Anti-Hallucination RAG):** Ask arbitrary questions about the uploaded resume with strictly verified answers and exact page citations (`Source 1 (Page X)`).
* **📊 Resume Intelligence Dashboard:** Auto-extracts candidate headline, years of experience, skill pills, and project impact summaries.
* **📋 Candidate Scorecard & Report Export:** Tracks performance across all interview rounds and generates a downloadable markdown evaluation report.
* **🧪 Offline Demo Mode:** Built-in simulation toggle allows testing the complete UI and interview workflow without requiring an immediate API key.

---

## 🏗️ Architecture & RAG Pipeline

```text
       ┌────────────────────────┐
       │   Uploaded Resume PDF   │
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │  Page Text Extraction  │ (pypdf)
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │   Recursive Chunking   │ (700 chars + 120 overlap + metadata)
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │   Vector Embeddings    │ (Google text-embedding-004 / Cosine)
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │   FAISS Vector Index   │
       └───────────┬────────────┘
                   │
         ┌─────────┴─────────┐
         ▼                   ▼
┌──────────────────┐  ┌──────────────────┐
│  Mock Interview  │  │  Document Q&A   │
│  Round Evaluator │  │ Context Injector │
└────────┬─────────┘  └────────┬─────────┘
         │                     │
         └─────────┬───────────┘
                   ▼
       ┌────────────────────────┐
       │    Google Gemini AI    │
       └───────────┬────────────┘
                   │
                   ▼
       ┌────────────────────────┐
       │ Real-Time Scorecard UI │ (Streamlit Dark Luxury Theme)
       └────────────────────────┘
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
| :--- | :--- |
| **Python 3.11+** | Backend Programming Language |
| **Google Gemini API** (`google-genai` / `google-generativeai`) | LLM for question generation, answer evaluation, and RAG synthesis |
| **FAISS (Facebook AI Similarity Search)** | Vector database for sub-millisecond similarity search |
| **PyPDF** | PDF text parsing and extraction |
| **Streamlit** | Reactive Frontend UI with custom CSS glassmorphism styling |
| **python-dotenv** | Secure environment configuration management |

---

## 📁 Repository Structure

```text
ai-chat/
│
├── app.py                      # Master Streamlit application & state management
├── requirements.txt            # Pinned dependencies
├── .env.example                # Configuration template
├── .gitignore                  # Git safeguard rules (ignores .env, venv, cache)
├── README.md                   # Complete documentation
│
├── data/                       # Directory for local sample documents
│   └── .gitkeep
│
├── vectorstore/                # FAISS vector index local persistence
│   └── .gitkeep
│
└── utils/                      # Modular backend packages
    ├── __init__.py
    ├── pdf_processor.py        # PDF extraction, cleaning & recursive chunking
    ├── gemini_service.py       # Gemini API client, question generator, STAR evaluator & RAG
    ├── vector_store.py         # FAISS vector index wrapper with cosine similarity search
    └── prompts.py              # System instructions & interview prompts
```

---

## 🚀 Quickstart & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Hari0-04/ai-chat.git
cd ai-chat
```

### 2. Create and Activate Virtual Environment
* **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```
* **Windows:**
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Open `.env` and add your **Google Gemini API Key**:
```bash
GEMINI_API_KEY=AIzaSy...
```
*(Get a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey))*

### 5. Launch the Application
```bash
streamlit run app.py
```
Open your browser at **`http://localhost:8501`**.

---

## 📖 How to Use

1. **Upload Resume:** Select any standard PDF resume in the sidebar.
2. **Configure Role & Difficulty:** Choose your target role (*Full Stack, AI/ML, Backend, DevOps, etc.*) and difficulty level.
3. **Start Interview:** Click **"🚀 Start Interview"**.
4. **Answer Questions:** Navigate to the **🎙️ Live Mock Interview** tab and answer the tailored technical questions.
5. **Review Scorecard:** View your round-by-round ratings, strengths, areas for growth, and download the full **Evaluation Report**.
6. **Ask Questions:** Use the **💬 Document Q&A** tab to perform semantic searches and question answering against your uploaded document.

---

## 🔒 Security Best Practices
* `.env` is listed in `.gitignore` to prevent leaking API keys.
* Never commit hard-coded credentials to public repositories.

---

## 🤝 Contributing & License
Contributions, issues, and feature requests are welcome!
Licensed under the [MIT License](LICENSE).
