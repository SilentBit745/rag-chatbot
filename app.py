
import ast
import operator
import os
import glob

import gradio as gr
from dotenv import load_dotenv
from duckduckgo_search import DDGS

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader

load_dotenv()

# 1. Gemini
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 2. Load ChromaDB
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = Chroma(
    collection_name="ai_research",
    embedding_function=embeddings,
    persist_directory="chroma_db"
)


# 3. TOOL: DOCUMENT SEARCH
@tool
def document_search(query: str) -> str:
    """Search the indexed research PDFs and return relevant text with PDF citations."""
    docs = db.similarity_search(query, k=5)

    if not docs:
        return "No relevant information found in the PDFs."

    results = []

    for doc in docs:
        source = doc.metadata.get("source", "Unknown PDF")
        page = doc.metadata.get("page", 0) + 1

        results.append(
            f"Source: {source}, Page: {page}\n{doc.page_content}"
        )

    return "\n\n".join(results)


# 4. TOOL: WEB SEARCH
@tool
def web_search(query: str) -> str:
    """Search the internet for current information, news and latest developments."""
    try:
        results = DDGS().text(query, max_results=5)

        if not results:
            return "No web results found."

        output = []

        for item in results:
            output.append(
                f"Title: {item.get('title', '')}\n"
                f"Description: {item.get('body', '')}\n"
                f"URL: {item.get('href', '')}"
            )

        return "\n\n".join(output)

    except Exception as e:
        return f"Web search failed: {str(e)}"


# 5. TOOL: CALCULATOR
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_calculate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = safe_calculate(node.left)
        right = safe_calculate(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent too large.")

        return OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](safe_calculate(node.operand))

    raise ValueError("Invalid mathematical expression.")


@tool
def calculator(expression: str) -> str:
    """Calculate mathematical expressions using arithmetic operations."""
    try:
        expression = expression.replace("×", "*").replace("÷", "/")
        tree = ast.parse(expression, mode="eval")
        answer = safe_calculate(tree.body)
        return f"Answer: {answer}"

    except Exception as e:
        return f"Calculation error: {str(e)}"


# 6. CREATE A REAL LANGCHAIN AGENT
tools = [document_search, web_search, calculator]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
You are an AI Research Assistant.

You have three tools:

1. document_search: Search the user's research PDFs.
2. web_search: Find current information from the internet.
3. calculator: Solve mathematical calculations.

TOOL RULES:
- For questions about research papers or indexed documents, use document_search.
- For latest news, current information and recent developments, use web_search.
- For calculations, use calculator.
- Prefer one appropriate tool for each question.
- Do not use document_search for a simple calculation.
- Do not use web_search when the user asks about information in their PDFs.
- Never invent facts or sources.
- Include PDF filenames and page numbers when using document_search.
- Include source URLs when using web_search.
- If the documents do not contain the answer, clearly say so.
- Explain answers in simple language.
"""
)


# 7. CONVERSATIONAL MEMORY
def history_to_text(history):
    messages = []

    for item in history or []:
        if isinstance(item, dict):
            role = item.get("role", "")
            content = item.get("content", "")

        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            role = "user"
            content = item[0]

            if content:
                messages.append(f"User: {content}")

            if item[1]:
                messages.append(f"Assistant: {item[1]}")

            continue
        else:
            continue

        if isinstance(content, str) and content:
            messages.append(f"{role}: {content}")

    return messages


def make_memory(history, mode):
    messages = history_to_text(history)

    if mode == "buffer":
        return "\n".join(messages)

    if mode == "window":
        return "\n".join(messages[-5:])

    if mode == "summary":
        if len(messages) <= 5:
            return "\n".join(messages)

        older = "\n".join(messages[:-5])

        summary = llm.invoke(
            "Summarize this conversation briefly. "
            "Keep important facts and user preferences:\n" + older
        )

        summary_text = summary.content

        if not isinstance(summary_text, str):
            summary_text = str(summary_text)

        return (
            "Earlier conversation summary:\n"
            + summary_text
            + "\nRecent messages:\n"
            + "\n".join(messages[-5:])
        )

    return ""


# 8. CHAT FUNCTION
def chat(message, history, memory_mode):
    try:
        memory = make_memory(history, memory_mode)

        prompt = f"""
Conversation memory:
{memory}

Current user question:
{message}

Answer the current question using the appropriate tool.
"""

        result = agent.invoke({
            "messages": [
                {"role": "user", "content": prompt}
            ]
        })

        messages = result["messages"]

        answer = messages[-1].content

        if isinstance(answer, list):
            answer = "\n".join(
                str(part.get("text", part))
                if isinstance(part, dict)
                else str(part)
                for part in answer
            )

        used_tools = []

        for msg in messages:
            if getattr(msg, "type", "") == "tool":
                name = getattr(msg, "name", None)

                if name and name not in used_tools:
                    used_tools.append(name)

        tool_names = {
            "document_search": "Document Search",
            "web_search": "Web Search",
            "calculator": "Calculator"
        }

        if used_tools:
            labels = [tool_names.get(name, name) for name in used_tools]
            answer += "\n\n**Tools used:** " + ", ".join(labels)

        return answer

    except Exception as e:
        return f"An error occurred: {str(e)}"


# 9. GRADIO INTERFACE
demo = gr.ChatInterface(
    fn=chat,
    title="AI Research Assistant",
    description=(
        "Ask questions about 50+ AI research papers "
        "using Gemini, LangChain and ChromaDB."
    ),
    additional_inputs=[
        gr.Radio(
            choices=["buffer", "window", "summary"],
            value="window",
            label="Memory Mode"
        )
    ],
    examples=[
        ["What is machine learning?", "window"],
        ["Explain deep learning.", "window"],
        ["What are neural networks?", "buffer"],
        ["What are the latest developments in AI?", "summary"],
        ["Calculate 250 * 45", "window"]
    ]
)


if __name__ == "__main__":
    demo.launch()
