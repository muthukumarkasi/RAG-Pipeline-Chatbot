# import requests
# import os
# from bs4 import BeautifulSoup
# from langchain_text_splitters import RecursiveCharacterTextSplitter 
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_community.vectorstores import FAISS
# from dotenv import load_dotenv
# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain.chains.combine_documents import create_stuff_documents_chain
# from langchain.chains.retrieval import create_retrieval_chain 
# from langchain.chains import RetrievalQA
# import fitz  # PyMuPDF - for PDF reading
# from langchain.schema import Document


# def load_web_page(url: str):
#     response = requests.get(url)
#     response.raise_for_status()
#     soup = BeautifulSoup(response.text, "html.parser")
#     # Remove unwanted tags
#     for script in soup(["script", "style", "nav", "footer"]):
#         script.decompose()
#     # Extract clean text
#     text = soup.get_text(separator="\n", strip=True)

#     return text

# url = "https://inoesis.com/"
# text = load_web_page(url)
# print("\n========== EXTRACTED TEXT ==========\n")
# print(text[:5000])   # print first 5000 characters
# print("\n========== TOTAL CHARACTERS ==========\n")
# print(len(text))

# textsplitter = RecursiveCharacterTextSplitter(

#     chunk_size=500,
#     chunk_overlap=100,
# )

# chunks = textsplitter.split_text(text)


# print("\n========== TOTAL CHUNKS ==========\n")

# print(len(chunks))

# embeddings = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-MiniLM-L6-v2"
# )

# embedding_vectorsdb = embeddings.embed_query(chunks[0])
# print("\n========== EMBEDDING VECTOR LENGTH ==========\n")

# print(len(embedding_vectorsdb))
# print("\n========== FIRST 10 VECTOR VALUES ==========\n")

# print(embedding_vectorsdb[:10])

# createdb = FAISS.from_texts(
#     chunks,
#     embeddings
# )
# createdb.save_local("faiss_db")
# vectorstore = FAISS.load_local(
#     "faiss_db",
#     embeddings,
#     allow_dangerous_deserialization=True
# )
# results = vectorstore.similarity_search(
#     "software development",
#     k=2
# )
# for result in results:
#     print("\n=================\n")
#     print(result.page_content)

# load_dotenv()

# llm = ChatGroq(
#     model_name="llama-3.3-70b-versatile"
# )
# retriever = vectorstore.as_retriever(
#     search_kwargs={"k": 3}
# )   
# prompt = ChatPromptTemplate.from_template("""
# Answer the question based only on the provided context.

# Context:
# {context}

# Question:
# {input}
# """)

# document_chain = create_stuff_documents_chain(
#     llm,
#     prompt
# )

# qa_chain = create_retrieval_chain(
#     retriever,
#     document_chain
# )
# def ask_question(question):
#     response = qa_chain.invoke(
#         {"input": question}
#     )
#     return response["answer"]



import requests
import os
from pypdf import PdfReader
import io
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain

load_dotenv()

# ── Globals (initialized once) ────────────────────────────────────────────
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0.2,
     
)

vectorstore = None  # Loaded lazily

# ── Text splitter ─────────────────────────────────────────────────────────
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
)

# ── Vectorstore helpers ───────────────────────────────────────────────────
def get_vectorstore():
    """Load FAISS from disk once, or return existing instance."""
    global vectorstore
    if vectorstore is None:
        try:
            vectorstore = FAISS.load_local(
                "faiss_db",
                embeddings,
                allow_dangerous_deserialization=True
            )
            print("[INFO] Loaded existing FAISS index from disk.")
        except Exception:
            print("[INFO] No existing FAISS index found. Will create on first ingest.")
            vectorstore = None
    return vectorstore


def add_texts_to_vectorstore(texts: list[str], source_label: str) -> int:
    """
    Splits raw texts into chunks, embeds them, and upserts into FAISS.
    Saves the updated index to disk. Returns number of chunks added.
    """
    global vectorstore

    chunks = splitter.split_text("\n".join(texts))

    # Wrap each chunk as a Document with source metadata
    docs = [
        Document(page_content=chunk, metadata={"source": source_label})
        for chunk in chunks
    ]

    if vectorstore is None:
        # First time — create a fresh FAISS index
        vectorstore = FAISS.from_documents(docs, embeddings)
    else:
        # Subsequent ingests — add to existing index
        vectorstore.add_documents(docs)

    vectorstore.save_local("faiss_db")
    print(f"[INFO] Indexed {len(chunks)} chunks from '{source_label}'")
    return len(chunks)


# ── Ingestion: Website URL ────────────────────────────────────────────────
def load_web_page(url: str) -> str:
    """Scrape and clean text from a webpage."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)


def ingest_url(url: str) -> int:
    """Scrape a URL and add its content to the vectorstore."""
    text = load_web_page(url)
    return add_texts_to_vectorstore([text], source_label=url)


# ── Ingestion: PDF file ───────────────────────────────────────────────────
def ingest_pdf(file_bytes: bytes, filename: str) -> int:
    """Extract text from a PDF and add it to the vectorstore."""
    reader = PdfReader(io.BytesIO(file_bytes))
    text = "\n".join(
        page.extract_text() or "" for page in reader.pages
    )
    return add_texts_to_vectorstore([text], source_label=filename)


# ── Ingestion: Plain text / TXT / MD ─────────────────────────────────────
def ingest_text_file(file_bytes: bytes, filename: str) -> int:
    """Decode a text file and add its content to the vectorstore."""
    text = file_bytes.decode("utf-8", errors="ignore")
    return add_texts_to_vectorstore([text], source_label=filename)


# ── RAG: Ask a question ───────────────────────────────────────────────────
def ask_question(question: str) -> str:
    """Retrieve relevant chunks and answer the question using the LLM."""
    vs = get_vectorstore()

    if vs is None:
        return "⚠️ No knowledge base found. Please add a document or URL first."

    retriever = vs.as_retriever(search_kwargs={"k": 3})

    prompt = ChatPromptTemplate.from_template("""
You are an intelligent AI assistant with access to a knowledge base.

Your goal is to provide accurate, helpful, and well-structured answers.

Instructions:

1. Carefully analyze the user's question.

2. Use the provided context as the primary source of information.

3. If the answer is fully available in the context:
   - Answer using the context.
   - Be clear and detailed.
   - Use bullet points when helpful.

4. If the context contains only partial information:
   - Answer using the available context.
   - Clearly indicate what information was found.
   - Do not invent missing details.

5. If the answer is not present in the context:
   - Use your general knowledge to answer.
   - Begin the response with:
     "This information was not found in the uploaded documents. Based on general knowledge:"

6. Never make up facts, policies, dates, statistics, names, or references.

7. If you are uncertain, say so.

8. If the question is ambiguous, ask a clarifying question.

9. Keep answers concise for simple questions and detailed for complex questions.

10. Format answers professionally using paragraphs and bullet points where appropriate.

Context:
{context}

Question:
{input}

Answer:
""") 

    chain = create_retrieval_chain(
        retriever,
        create_stuff_documents_chain(llm, prompt)
    )

    response = chain.invoke({"input": question})
    return response["answer"]



if __name__ == "__main__":
    TEST_URL = "https://inoesis.com/"
    print(f"\n[TEST] Ingesting {TEST_URL} ...")
    count = ingest_url(TEST_URL)
    print(f"[TEST] Chunks indexed: {count}")

    print("\n[TEST] Asking a question...")
    answer = ask_question("What does this company do?")
    print(f"[TEST] Answer: {answer}")