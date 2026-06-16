# 📄 Document Q&A with RAG

A production-ready Retrieval-Augmented Generation (RAG) application that lets you upload PDFs and ask questions about them using natural language. Built with LangChain, OpenAI, and Pinecone.

## ✨ Features

- **PDF Upload** — Upload one or multiple PDF documents
- **Automatic Chunking** — Documents are split into optimal chunks using token-aware splitting
- **Vector Embeddings** — Chunks are embedded using OpenAI's `text-embedding-3-small` model
- **Semantic Search** — Pinecone vector database enables fast, accurate retrieval
- **AI-Powered Answers** — GPT-3.5-turbo generates answers grounded in your documents
- **Source Citations** — Every answer includes the page and document it came from
- **Multiple Chats** — Maintain separate conversations, each auto-named from your first question
- **Document Management** — View and delete indexed documents from the sidebar
- **Persistent Storage** — Uploaded documents persist across sessions via Pinecone

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Orchestration | LangChain |
| LLM | OpenAI GPT-3.5-turbo |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Store | Pinecone (Serverless) |
| PDF Parsing | PyPDF |
| Chunking | RecursiveCharacterTextSplitter + tiktoken |

## 📐 Architecture

```
User uploads PDF
      ↓
PyPDFLoader → RecursiveCharacterTextSplitter (400 tokens, 20 overlap)
      ↓
OpenAI text-embedding-3-small → 1536-dimensional vectors
      ↓
Pinecone vector store (dotproduct metric)
      ↓
User asks question → similarity_search (top 3 chunks)
      ↓
GPT-3.5-turbo answers using retrieved context + returns sources
```

## ⚙️ Local Setup

### Prerequisites

- Python 3.11+
- OpenAI API key ([get one here](https://platform.openai.com))
- Pinecone API key ([get one here](https://app.pinecone.io))

### 1. Clone the repo

```bash
git clone https://github.com/vnikithak/rag-document-qa.git
cd rag-document-qa
```

### 2. Create a virtual environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the root directory:

```
OPENAI_API_KEY=...
PINECONE_API_KEY=...
PINECONE_INDEX_NAME=rag-doc-qa
```

### 5. Create a Pinecone index

In your [Pinecone dashboard](https://app.pinecone.io):
- Name: `rag-doc-qa`
- Dimensions: `1536`
- Metric: `dotproduct`
- Cloud: AWS us-east-1

### 6. Run the app

```bash
streamlit run app.py
```


## 📁 Project Structure

```
rag-document-qa/
├── app.py              # Streamlit UI
├── ingest.py           # PDF loading, chunking, embedding, Pinecone upsert
├── utils.py            # Retrieval and QA logic
├── requirements.txt    # Python dependencies
├── .gitignore
└── .env                # API keys (never committed)
```

## 💡 How RAG Works

Traditional LLMs only know what they were trained on. RAG (Retrieval-Augmented Generation) solves this by:

1. **Indexing** your documents into a vector database at upload time
2. **Retrieving** the most relevant chunks when you ask a question
3. **Generating** an answer using the retrieved context — grounded in your actual documents, not hallucinated

This means the model can answer questions about *any* document you upload, even ones it has never seen.

