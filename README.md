# 🎓 Smart Study Filter AI
> **"Stop studying everything. Start studying what matters."**

Smart Study Filter is an intelligent Django-based web application that helps students master their exams by using **Google Gemini 2.5 Flash AI** to cross-reference lecture notes against course outlines or past papers. It automatically strips away "filler" content and generates a laser-focused study guide tailored to specific exam requirements.

---

## ✨ Key Features
* **Multi-PDF Processing:** Upload up to 17 lecture notes and multiple past papers/outlines simultaneously. The system merges them into optimized in-memory streams.
* **Context-Aware AI Filtering:** Uses Gemini AI to ignore content not mentioned in the exam outline, reducing study volume by focusing on high-yield topics.
* **Past Paper Solver:** Automatically extracts questions from past papers and answers them using *only* the provided lecture notes.
* **Study Dashboard:** A centralized library to manage your history, view guides online, or export them to formatted PDFs.
* **Security First:** Implements `.env` protection for API keys and a dynamic `ALLOWED_HOSTS` configuration for secure hosting.

---

## 🚀 Tech Stack
* **Backend:** Python 3.12+, Django 5.x
* **AI Engine:** Google Gemini 2.5 Flash (Generative AI)
* **PDF Logic:** PyPDF (In-memory stream manipulation)
* **Frontend:** Tailwind CSS (Responsive Design)
* **Database:** SQLite (Local Development) / PostgreSQL (Production ready)

---

## 🛠️ Installation & Setup

### 1. Clone the repository
```bash
git clone [https://github.com/YOUR_USERNAME/exam_prep_project.git](https://github.com/YOUR_USERNAME/exam_prep_project.git)
cd exam_prep_project