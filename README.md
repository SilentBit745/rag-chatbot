
# AI Research Assistant

An AI chatbot that reads research papers and answers questions about them.

## What is this project?

This project helps people understand research papers without reading every page.

You can ask questions in simple English and get answers using AI.

It can also search the internet and solve maths problems.

## Why did I build it?

Reading many research papers takes time.

Finding specific information in hundreds of pages can be difficult.

I built this project to make research easier, faster and simpler.

## What can it do?

- **Ask questions:** Chat with your research papers.
- **Search documents:** Find useful information from PDF files.
- **Web search:** Find recent information from the internet.
- **Calculator:** Solve mathematical problems.
- **Source citations:** See which PDF and page an answer came from.
- **Chat memory:** Remember conversations using three modes:
  - Buffer: remembers the full conversation.
  - Window: remembers recent messages.
  - Summary: keeps a short summary of older messages.

## How does it work?

1. Download research papers in PDF format.
2. Extract text from the PDFs.
3. Split the text into smaller parts.
4. Convert the text into numerical vectors (embeddings).
5. Store the vectors in ChromaDB.
6. Search for relevant information when a user asks a question.
7. Send the relevant information to Gemini.
8. Generate an answer with source citations.

A LangChain agent chooses the right tool:
- Document Search
- Web Search
- Calculator

## Technologies Used

- Python
- LangChain
- Google Gemini API
- ChromaDB
- Hugging Face
- Sentence Transformers
- Gradio
- DuckDuckGo Search

## Where is it useful?

- Students studying research papers.
- Researchers looking for specific information.
- Developers learning about AI and RAG.
- People who want to understand technical documents.
- Anyone who wants to search large PDF collections quickly.

## How to Run This Project

### 1. Clone the repository

```bash
git clone https://github.com/SilentBit745/rag-chatbot.git
cd rag-chatbot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install the required libraries

```bash
pip install -r requirements.txt
```

### 5. Add your Gemini API key

Create a file named `.env` in the main project folder.

Add:

```text
GOOGLE_API_KEY=your_gemini_api_key
```

### 6. Download PDF research papers

```bash
python download_pdfs.py
```

### 7. Create the searchable database

```bash
python src/index_pdfs.py
```

### 8. Start the chatbot

```bash
python app.py
```

Open the local Gradio URL shown in your terminal.

## Project Structure

```text
rag-chatbot/
│
├── app.py
├── download_pdfs.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── docs/
│   └── Research PDFs
│
├── src/
│   └── index_pdfs.py
│
└── chroma_db/
    └── Vector Database
```

## Future Improvements

- Support more document formats.
- Improve answer accuracy.
- Add user login.
- Deploy the chatbot online.
- Support larger document collections.
