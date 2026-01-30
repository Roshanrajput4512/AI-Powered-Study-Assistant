"""
AI Study Assistant (Streamlit)
- Upload PDF or paste text
- Generate summary
- Generate either Multiple-Choice or Single-Answer questions
- "Show Answers" toggle for both quiz types
- Optional text-to-speech
"""

import os
import tempfile
from typing import List
import streamlit as st
import fitz  # PyMuPDF
import pdfplumber
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
try:
    from gtts import gTTS
    HAVE_GTTS = True
except Exception:
    HAVE_GTTS = False


# -----------------------------
# Setup
# -----------------------------
st.set_page_config(page_title="AI Study Assistant", layout="wide")

st.title("📘 AI Study Assistant")
st.markdown(
    """
This app helps students learn faster:
1. Upload a PDF or paste text  
2. Get a **clear, student-friendly summary**  
3. Generate **Multiple-Choice** or **Single-Answer** questions  
4. Click **Show Answers** to reveal correct answers  
"""
)

# -----------------------------
# API Key and Client Setup
# -----------------------------
GROQ_KEY = os.getenv("GROQ_API_KEY")
GROQ_BASE = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

if GROQ_KEY:
    client = OpenAI(api_key=GROQ_KEY, base_url=GROQ_BASE)
    DEFAULT_MODEL = "openai/gpt-oss-20b"
elif OPENAI_KEY:
    client = OpenAI(api_key=OPENAI_KEY)
    DEFAULT_MODEL = "gpt-4o-mini"
else:
    client = None
    DEFAULT_MODEL = None
    st.warning("⚠️ Please set your GROQ_API_KEY or OPENAI_API_KEY environment variable.")


# -----------------------------
# Helpers
# -----------------------------
def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Extract text from PDF using fitz and pdfplumber."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(pdf_bytes)
        tmp_path = tmp.name

    text = ""
    try:
        with fitz.open(tmp_path) as doc:
            for page in doc:
                text += page.get_text() + "\n"
    except Exception:
        pass

    if not text.strip():
        try:
            with pdfplumber.open(tmp_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception:
            text = ""

    os.remove(tmp_path)
    return text


def call_model(prompt: str, max_tokens=400, model=None):
    """Call the OpenAI or Groq model."""
    if not client:
        return "Error: No API client configured."
    if not model:
        model = DEFAULT_MODEL
    try:
        response = client.responses.create(
            model=model,
            input=prompt,
            temperature=0.3,
            max_output_tokens=max_tokens,
        )
        return getattr(response, "output_text", str(response))
    except Exception as e:
        return f"Error calling model: {e}"


def chunk_text(text: str, chunk_chars: int = 3500) -> List[str]:
    """Split long text into manageable chunks."""
    return [text[i:i + chunk_chars] for i in range(0, len(text), chunk_chars)]


# -----------------------------
# Sidebar Settings
# -----------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    model_name = st.text_input("Model", DEFAULT_MODEL or "")
    max_tokens_summary = st.slider("Max tokens (summary)", 100, 2000, 400)
    max_tokens_quiz = st.slider("Max tokens (quiz)", 100, 2000, 600)
    tts_enabled = st.checkbox("Enable TTS (if gTTS installed)", value=False)

# -----------------------------
# Input Section
# -----------------------------
st.subheader("📝 Input")
uploaded_pdf = st.file_uploader("Upload PDF", type=["pdf"])
pasted_text = st.text_area("Or paste text here", height=200)

col1, col2, col3 = st.columns(3)
summarize_btn = col1.button("✨ Generate Summary")
mcq_btn = col2.button("🟩 Generate Multiple Choice Questions")
single_btn = col3.button("🟦 Generate Single Answer Questions")

# "Show Answers" toggle
show_answers = st.checkbox("👁️ Show Answers", value=False)

# -----------------------------
# Extract Text
# -----------------------------
input_text = ""
if uploaded_pdf:
    pdf_bytes = uploaded_pdf.read()
    input_text = extract_text_from_pdf_bytes(pdf_bytes)
    st.success(f"✅ Extracted {len(input_text)} characters from PDF.")
elif pasted_text:
    input_text = pasted_text.strip()

# -----------------------------
# Summarization
# -----------------------------
if summarize_btn:
    if not input_text.strip():
        st.error("Please upload or paste text first.")
    else:
        with st.spinner("Generating summary..."):
            chunks = chunk_text(input_text)
            summaries = []
            for i, chunk in enumerate(chunks):
                prompt = f"Summarize this content clearly and concisely for students:\n\n{chunk}"
                result = call_model(prompt, max_tokens=max_tokens_summary, model=model_name)
                summaries.append(result.strip())

            final_summary = summaries[0]
            if len(summaries) > 1:
                combo_prompt = (
                    "Combine the following summaries into a single, coherent summary:\n\n"
                    + "\n\n".join(summaries)
                )
                final_summary = call_model(combo_prompt, max_tokens=max_tokens_summary, model=model_name)

            st.session_state["summary"] = final_summary
            st.success("✅ Summary generated successfully!")


# -----------------------------
# Quiz Generation (MCQ or Single)
# -----------------------------
if mcq_btn or single_btn:
    summary_text = st.session_state.get("summary", "")
    if not summary_text.strip():
        st.error("Please generate a summary first.")
    else:
        with st.spinner("Generating quiz..."):
            if mcq_btn:
                prompt = (
                    "Create 10 multiple-choice questions (each with 4 options labeled A–D) "
                    "based on the content below. Clearly mark the correct answer (e.g., 'Answer: B').\n\n"
                    f"Content:\n{summary_text}"
                )
                quiz_output = call_model(prompt, max_tokens=max_tokens_quiz, model=model_name)
                st.session_state["quiz_type"] = "MCQ"
            else:
                prompt = (
                    "Create 5 single-answer questions (each with a short, one-line answer) "
                    "based on the following summary. Format like:\n\n"
                    "1. Question?\nAnswer: ...\n\n"
                    f"Content:\n{summary_text}"
                )
                quiz_output = call_model(prompt, max_tokens=max_tokens_quiz, model=model_name)
                st.session_state["quiz_type"] = "Single"

            st.session_state["quiz_full"] = quiz_output.strip()
            st.success("✅ Quiz generated successfully!")


# -----------------------------
# Display Output
# -----------------------------
st.markdown("---")
st.subheader("📄 Summary")
if "summary" in st.session_state:
    st.text_area("Summary", st.session_state["summary"], height=180)
    st.download_button("📥 Download Summary", st.session_state["summary"], "summary.txt")

st.subheader("🎯 Quiz")
if "quiz_full" in st.session_state:
    full_quiz = st.session_state["quiz_full"]

    # If "Show Answers" is OFF, hide answers (lines starting with "Answer:")
    if not show_answers:
        filtered_lines = [
            line for line in full_quiz.splitlines() if not line.strip().lower().startswith("answer:")
        ]
        display_quiz = "\n".join(filtered_lines)
    else:
        display_quiz = full_quiz

    st.text_area("Quiz", display_quiz, height=250)
    st.download_button("📥 Download Quiz", full_quiz, "quiz.txt")


# -----------------------------
# Optional TTS
# -----------------------------
if tts_enabled and HAVE_GTTS:
    st.markdown("---")
    st.subheader("🔊 Text-to-Speech")
    tts_choice = st.selectbox("Play audio for:", ["Summary", "Quiz"])
    if st.button("▶️ Play Audio"):
        text = (
            st.session_state.get("summary", "")
            if tts_choice == "Summary"
            else st.session_state.get("quiz_full", "")
        )
        if not text.strip():
            st.error("No text to read.")
        else:
            tts = gTTS(text)
            tmp_audio = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
            tts.save(tmp_audio.name)
            st.audio(tmp_audio.name, format="audio/mp3")
            os.remove(tmp_audio.name)
elif tts_enabled:
    st.warning("⚠️ gTTS not installed. Run: pip install gTTS")

# -----------------------------
# Footer
# -----------------------------
st.markdown("---")
st.caption("Made with ❤️ using Streamlit + Groq/OpenAI | Supports both MCQ and Single-Answer questions.")

