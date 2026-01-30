// ---------- configuration ----------
const BASE_URL = "http://127.0.0.1:8000";
const UPLOAD_PDF_URL = BASE_URL + "/upload_pdf";
const GENERATE_QUIZ_URL = BASE_URL + "/generate_quiz";
const SHOW_ANSWERS_URL = BASE_URL + "/show_answers";

// ---------- elements ----------
const pdfFile = document.getElementById("pdfFile");
const uploadPdfBtn = document.getElementById("uploadPdfBtn");
const uploadStatus = document.getElementById("uploadStatus");
const sourceText = document.getElementById("sourceText");

const genMcq = document.getElementById("genMcq");
const genSingle = document.getElementById("genSingle");
const clearBtn = document.getElementById("clearBtn");
const summaryOut = document.getElementById("summaryOut");
const quizOut = document.getElementById("quizOut");
const copySummary = document.getElementById("copySummary");
const downloadSummary = document.getElementById("downloadSummary");
const copyQuiz = document.getElementById("copyQuiz");
const downloadQuiz = document.getElementById("downloadQuiz");
const showAnswersCheckbox = document.getElementById("showAnswers");
const showAnswersBtn = document.getElementById("showAnswersBtn");
const hideAnswersBtn = document.getElementById("hideAnswersBtn");
const quizStatus = document.getElementById("quizStatus");
const apiStatus = document.getElementById("apiStatus");

// ---------- helper ----------
function setStatus(el, txt, color = "") {
  el.textContent = txt;
  el.style.color = color || "";
}

// ---------- API calls ----------
async function postPdf(file) {
  const fd = new FormData();
  fd.append("file", file);
  setStatus(uploadStatus, "Uploading...");
  try {
    const res = await fetch(UPLOAD_PDF_URL, { method: "POST", body: fd });
    const data = await res.json();
    summaryOut.textContent = data.summary;
    sourceText.value = data.summary;
    setStatus(uploadStatus, "Summary extracted ✅", "var(--success)");
  } catch (err) {
    setStatus(uploadStatus, "Upload failed", "var(--danger)");
  }
}

async function generateQuiz(type) {
  const text = sourceText.value.trim();
  if (!text) return alert("Paste text or upload PDF first.");
  quizStatus.textContent = "Generating...";
  try {
    const res = await fetch(`${BASE_URL}/generate_quiz_${type}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();
    quizOut.dataset.raw = data.quiz;
    quizOut.textContent = showAnswersCheckbox.checked
      ? data.quiz
      : hideAnswersFromText(data.quiz);
    setStatus(quizStatus, "Quiz ready ✅", "var(--success)");
  } catch (e) {
    setStatus(quizStatus, "Error", "var(--danger)");
  }
}

function hideAnswersFromText(text) {
  return text
    .split(/\r?\n/)
    .filter(
      (line) =>
        !/^answer[:\-\s]/i.test(line.trim()) &&
        !/^correct\s*answer/i.test(line.trim())
    )
    .join("\n");
}

// ---------- events ----------
uploadPdfBtn.addEventListener("click", () => {
  const file = pdfFile.files[0];
  if (!file) return alert("Please select a PDF first.");
  postPdf(file);
});
genMcq.addEventListener("click", () => generateQuiz("multiple"));
genSingle.addEventListener("click", () => generateQuiz("single"));
sourceText.value = "";
clearBtn.addEventListener("click", () => {
  summaryOut.textContent = "No summary yet.";
  quizOut.textContent = "No quiz yet.";
});
showAnswersBtn.addEventListener("click", () => {
  quizOut.textContent = quizOut.dataset.raw;
  showAnswersBtn.classList.add("hidden");
  hideAnswersBtn.classList.remove("hidden");
});
hideAnswersBtn.addEventListener("click", () => {
  quizOut.textContent = hideAnswersFromText(quizOut.dataset.raw);
  hideAnswersBtn.classList.add("hidden");
  showAnswersBtn.classList.remove("hidden");
});
