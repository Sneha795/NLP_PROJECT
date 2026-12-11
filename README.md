# PlacementAI – AI Resume Optimizer & ATS Analyzer

A full-stack Machine Learning web application that helps students optimize resumes for placements. Analyze resumes against job descriptions, get ATS scores, skill gap analysis, learning roadmaps, AI-powered improvements, and interview preparation.

## Features

- **JWT Authentication** with bcrypt password hashing
- **Three JD Input Modes**: Upload PDF/TXT, Paste text, or Generate from Company + Role (Gemini AI)
- **ML/NLP Pipeline**: Text preprocessing, skill extraction, Sentence-BERT / TF-IDF cosine similarity
- **Dashboard Analytics**: ATS gauge, skill pie chart, category chart, completeness chart, keyword coverage
- **Skill Gap Analysis** with personalized learning roadmaps
- **AI Resume Improvements** via Google Gemini (with smart fallbacks)
- **Project Suggestions** and **Interview Questions**
- **PDF Report Downloads** (Analysis, Roadmap, Improvements)
- **Analysis History** with view/delete/download
- **Admin Dashboard** with platform statistics

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, Vite, Axios, Recharts, CSS3 |
| Backend | Python, FastAPI, JWT, bcrypt |
| ML/NLP | Scikit-learn, Sentence Transformers, spaCy, Pandas, NumPy |
| Database | MongoDB |
| AI | Google Gemini API |

## Project Structure

```
placementai/
├── backend/          # FastAPI server
│   ├── routes/       # API routes
│   ├── services/     # Business logic
│   ├── models/       # Pydantic schemas
│   └── utils/        # Auth, DB, PDF extraction
├── ml/               # ML pipeline modules
│   ├── preprocessing/
│   ├── resume_parser/
│   ├── similarity/
│   └── recommendation/
├── frontend/         # React application
│   └── src/
│       ├── components/
│       ├── pages/
│       └── services/
└── sample_data/      # Sample resume & JD for testing
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB (local or Docker)
- Google Gemini API key (optional — fallbacks work without it)

## Quick Start

### 1. Start MongoDB

**Option A – Docker (recommended):**
```bash
docker-compose up -d
```

**Option B – Local MongoDB:**
Ensure MongoDB is running on `mongodb://localhost:27017`

### 2. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Edit `backend/.env` and add your Gemini API key (optional):
```
GEMINI_API_KEY=your-actual-gemini-api-key
```

Start the backend:
```bash
uvicorn main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Default Admin Account

| Email | Password |
|-------|----------|
| admin@placementai.com | admin123 |

## Usage Flow

1. **Register/Login** on the landing page
2. Go to **Analyze** and upload your resume (PDF or TXT)
3. Choose JD input method:
   - **Upload JD** – PDF/TXT file
   - **Paste JD** – paste job description text
   - **Company + Role** – AI generates representative JD
4. View **Results** with scores, charts, skill gaps, roadmap, improvements
5. **Download PDF reports** or view in **History**

## Sample Data

Use files in `sample_data/` for quick testing:
- `sample_resume.txt`
- `sample_jd.txt`

## ML Pipeline

1. Extract text from resume & JD (PDF/TXT)
2. Preprocess: lowercase, tokenization, stop words, lemmatization
3. Extract skills, education, projects, experience via NLP parser
4. Vectorize with Sentence-BERT (fallback: TF-IDF)
5. Calculate cosine similarity for ATS & match scores
6. Generate skill gap analysis and learning roadmap
7. Gemini AI for improvements, projects, and interview questions

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register user |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Current user |
| POST | `/api/analysis/analyze` | Run resume analysis |
| GET | `/api/analysis/history` | User analysis history |
| GET | `/api/analysis/{id}` | Get analysis details |
| DELETE | `/api/analysis/{id}` | Delete analysis |
| GET | `/api/analysis/{id}/download/{type}` | Download PDF report |
| GET | `/api/admin/stats` | Admin statistics |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| MONGODB_URI | MongoDB connection string | mongodb://localhost:27017 |
| DATABASE_NAME | Database name | placementai |
| JWT_SECRET | JWT signing secret | (change in production) |
| GEMINI_API_KEY | Google Gemini API key | (optional) |
| CORS_ORIGINS | Allowed frontend origins | http://localhost:5173 |

## License

MIT
