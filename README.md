AI Resume Screener

An AI-powered resume screening and candidate ranking system built using Python, FastAPI, React, and Tailwind CSS.

Overview

AI Resume Screener helps recruiters evaluate multiple resumes against a job description. It extracts candidate information, analyzes skills and experience, calculates matching scores, and ranks candidates based on job requirements.

Key Features

- User registration and login with JWT authentication
- Create and manage job descriptions
- Upload multiple PDF and DOCX resumes
- Automatic resume text extraction
- Skills, education, and experience analysis
- Hybrid resume matching using rule-based weighted scoring and TF-IDF semantic similarity
- Candidate ranking with percentage scores
- Matched skills, missing skills, and candidate strengths
- Candidate details and shortlisting
- Analytics dashboard with visual reports

Technology Stack

Frontend: React, Vite, Tailwind CSS, Recharts

Backend: Python, FastAPI

Database: SQLite

Authentication: JWT

Machine Learning / NLP: Rule-based weighted scoring, TF-IDF semantic similarity

Project Structure

AI-Resume-Screener/
├── backend/
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── extractor.py
│   ├── models.py
│   ├── scoring.py
│   ├── semantic_matching.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md

Installation and Setup

Backend

cd backend
python -m venv venv

Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Start the backend:

uvicorn main:app --reload

Backend API documentation:

http://127.0.0.1:8000/docs

Frontend

Open another terminal:

cd frontend
npm install
npm run dev

Open the Vite local URL displayed in the terminal.

Security

- Store API keys and secrets in environment variables.
- Never commit ".env" files.
- Use ".env.example" for configuration templates.
- Keep sensitive candidate information private.

Project Information

Developed as a Diploma in Information Technology project.

Project: AI Resume Screener