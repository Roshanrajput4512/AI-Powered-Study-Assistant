📘 AI Study Assistant – Automation & API Project
📌 Project Overview

AI Study Assistant is a Python-based application that automates the process of summarizing educational content and generating quizzes using AI.
The project includes a FastAPI backend for AI-powered APIs and a simple frontend UI to interact with the system.

It is designed to help students quickly understand study material and practice through automatically generated questions.

🎯 Key Features

📄 Upload PDF files and generate concise summaries

✍️ Paste text content and get instant AI summaries

📝 Automatically generate quiz questions with answers

⚡ Fast and lightweight REST APIs using FastAPI

🌐 Simple HTML/CSS/JS frontend for easy interaction

🧪 API health check endpoint for monitoring

🛠️ Tech Stack

Backend: Python, FastAPI

AI Integration: OpenAI/Groq API

PDF Processing: pdfplumber, PyMuPDF

Frontend: HTML, CSS, JavaScript

API Testing / Automation: PyTest (optional extension)

📂 Project Structure
AI-Study-Assistant/
│
├── app.py              # FastAPI backend with AI endpoints
├── index.html          # Frontend UI
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
└── .env                # API keys and environment variables

🔗 API Endpoints
Method	Endpoint	Description
GET	/	Welcome message
POST	/upload_pdf	Upload PDF & generate summary
POST	/summarize_pdf	Summarize uploaded PDF
POST	/generate_quiz	Generate quiz from text
GET	/health	API health check
🚀 How to Run the Project
1️⃣ Install dependencies
pip install -r requirements.txt

2️⃣ Add environment variables

Create a .env file:

GROQ_API_KEY=your_api_key_here

3️⃣ Start the backend
python app.py


Backend will run at:

http://127.0.0.1:8000

4️⃣ Open Frontend

Open index.html in your browser and start using the app.

🧠 Automation Concept Used

API automation for content summarization and quiz generation

Reusable AI prompt handling

Backend endpoints tested independently

Can be easily extended with PyTest for API automation testing

📈 Future Enhancements

User authentication

Database integration for saved quizzes

Full API automation test suite

Deployment on cloud (AWS / Render / Vercel)
