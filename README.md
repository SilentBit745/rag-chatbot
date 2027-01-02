
# AI Research Assistant

An AI powered research assistant that answers questions about 50+ AI research papers using Gemini, LangChain, ChromaDB and Gradio.

## Features

- PDF ingestion and document processing
- Semantic search using Hugging Face embeddings
- Vector storage with ChromaDB
- Retrieval-Augmented Generation (RAG)
- Gemini-powered responses
- LangChain agent with three custom tools:
  - Document Search
  - Web Search
  - Calculator
- Conversational memory:
  - Buffer
  - Window
  - Summary
- Gradio chat interface
- PDF source citations with page numbers

## Technologies

Python, LangChain, Gemini API, ChromaDB, Hugging Face, Sentence Transformers, Gradio.

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/SilentBit745/rag-chatbot.git
   cd rag-chatbot
   ```

2. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

3. Activate it:

   Windows:
   ```powershell
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file:

   ```text
   GOOGLE_API_KEY=your_gemini_api_key
   ```

6. Download the research PDFs:

   ```bash
   python download_pdfs.py
   ```

7. Index the PDFs:

   ```bash
   python src/index_pdfs.py
   ```

8. Start the application:

   ```bash
   python app.py
   ```

9. Open the local Gradio URL shown in the terminal.

## Project Structure

```text
rag-chatbot/
├── app.py
├── download_pdfs.py
├── requirements.txt
├── README.md
├── .env
├── .gitignore
├── docs/
├── src/
│   └── index_pdfs.py
└── chroma_db/
```

## Security

Never upload your `.env` file or API keys to GitHub.
