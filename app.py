"""
AI Study Assistant Backend (Simplified)
Features:
1. Summarize text
2. Upload PDF & summarize content
3. Generate quiz/questions with answers
"""

from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pdfplumber
from dotenv import load_dotenv
import os
from fastapi import FastAPI, File, UploadFile

# ------------------------------------------------------------------
# Setup
# ------------------------------------------------------------------
load_dotenv()

import  openai
from openai import OpenAI
import os
import uvicorn

api_key_groq=os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=api_key_groq,
    base_url="https://api.groq.com/openai/v1",
)


app = FastAPI(title="AI Study Assistant Backend")

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local testing
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------
# Request Models
# ------------------------------------------------------------------
class TextRequest(BaseModel):
    text: str


# ------------------------------------------------------------------
# Helper: Chat with OpenAI
# ------------------------------------------------------------------
def ask_openai(prompt: str, max_tokens: int = 400):
    """Helper to call OpenAI ChatCompletion API"""
    try:
        response = client.responses.create(
            model="openai/gpt-oss-20b",
            input=prompt,
            temperature=0.4,
        )
        return response.output_text
    except Exception as e:
        return f"Error from OpenAI: {str(e)}"


# ------------------------------------------------------------------
# Routes
# ------------------------------------------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to AI Study Assistant API!"}

    
import fitz  # PyMuPDF

@app.post("/summarize_pdf")
async def summarize_text(file: UploadFile=File(...)):
    """Summarize any given text"""
    pdf_bytes= await file.read()
    temp_path="temp.pdf"
    with open(temp_path,"wb") as f:
        f.write(pdf_bytes)
    text=""
    with fitz.open(temp_path) as doc:
        for page in doc:
            text=text+page.get_text()
    prompt = f"Summarize this educational content clearly and concisely for students:\n\n{text[:100]}"
    summary = ask_openai(prompt, max_tokens=300)
    print(summary)
    return {"summary": summary}

@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile):
    """Extract text from PDF and summarize it"""
    if not file.filename.lower().endswith(".pdf"):
        return {"error": "Please upload a valid PDF file."}

    # Read PDF content
    try:
        with pdfplumber.open(file.file) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        return {"error": "Failed to read the PDF file."}

    if not text.strip():
        return {"error": "No readable text found in PDF."}

    # Summarize extracted content
    prompt = f"Summarize this PDF content clearly for a student:\n\n{text[:4000]}"
    summary = ask_openai(prompt, max_tokens=300)

    return {"summary": summary}


@app.post("/generate_quiz")
async def generate_quiz(req: TextRequest):
    """Generate quiz questions and answers from summarized content"""
    prompt = (
        "Create 5 multiple-choice questions (4 options each) with correct answers "
        "from the following content. Format neatly:\n\n" + req.text
    )
    quiz = ask_openai(prompt, max_tokens=500)
    return {"quiz": quiz}


@app.get("/health")
def health_check():
    """Simple API health check"""
    return {"status": "ok", "message": "Backend running fine!"}



if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
















