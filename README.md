# VVCOE AI College Query Chatbot

A production-ready AI-powered college information chatbot for V V College of Engineering (VVCOE). It automatically crawls the college website, indexes the content into a FAISS vector database, and uses Google Gemini AI (RAG) to provide accurate, factual answers to student queries.

## 🚀 Features

- **Automated Web Crawler:** Automatically discovers and indexes content from the VVCOE official website.
- **RAG Pipeline:** Uses FAISS for semantic similarity search and Gemini AI for answer generation.
- **Document Support:** Admins can upload PDFs, DOCX, TXT, and CSV files to the knowledge base.
- **Hallucination Prevention:** Specifically instructed to only use the provided knowledge base.
- **Source Citations:** Provides clickable source URLs for generated answers.
- **Admin Dashboard:** Complete management of users, knowledge, crawler, analytics, and unanswered questions.
- **Role-Based Access Control:** Secure JWT authentication separating `user` and `admin` roles.

## 🛠️ Technology Stack

**Frontend:** React.js, Vite, Tailwind CSS, React Router, Recharts, Lucide React
**Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Passlib
**AI & RAG:** Google Gemini API, FAISS (CPU), Beautiful Soup 4
**Database:** PostgreSQL / Supabase
**Auth:** JWT (JSON Web Tokens)

## 📁 Project Structure

```
vvcoe-ai-college-chatbot/
├── backend/
│   ├── app/
│   │   ├── core/          # Config & Security
│   │   ├── crawler/       # Web Scraper
│   │   ├── database/      # SQLAlchemy session
│   │   ├── models/        # Database tables
│   │   ├── rag/           # Chunker & FAISS Indexer
│   │   ├── routes/        # FastAPI endpoints
│   │   ├── schemas/       # Pydantic validation
│   │   └── services/      # Gemini & Document Processing
│   ├── main.py            # FastAPI Entry Point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── admin/         # Admin Panel Components
│   │   ├── components/    # Reusable UI
│   │   ├── hooks/         # Custom React Hooks
│   │   ├── layouts/       # Page Layouts
│   │   ├── pages/         # Public/User Pages
│   │   ├── services/      # API Interceptors
│   │   ├── App.jsx        # Routing
│   │   └── main.jsx       # Entry Point
│   ├── tailwind.config.js
│   └── package.json
└── README.md
```

## ⚙️ Setup Instructions

### 1. Database Setup

Ensure you have PostgreSQL installed or use a Supabase project.
Create a database named `vvcoe_chatbot`.

### 2. Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt

# Copy env file and configure it
cp .env.example .env
```

**Required `.env` Variables:**
- `DATABASE_URL`: Your PostgreSQL connection string.
- `GEMINI_API_KEY`: Get this from Google AI Studio.

### 3. Frontend Setup

```bash
cd frontend
npm install
```

## 🏃‍♂️ Running the Application

### Start Backend

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```
*Note: The backend automatically creates database tables and a default admin user on startup.*

**Default Admin Credentials:**
- Email: `admin@vvcoe.org`
- Password: `Admin@123`

### Start Frontend

```bash
cd frontend
npm run dev
```

## 🧠 Building the Knowledge Base

1. Log in to the application as the Admin.
2. Navigate to the **Website Crawler** tab.
3. Click **Start Crawl**. The system will automatically explore the VVCOE website and build the vector database.
4. (Optional) Navigate to **Documents** to upload specific PDFs or syllabus documents.

## 🔒 Security

- Passwords are hashed using bcrypt.
- API is protected by JWT Bearer tokens.
- Admin routes explicitly verify the admin role.
- API keys and secrets are loaded securely from `.env`.
