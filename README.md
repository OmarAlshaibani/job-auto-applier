# Job Auto Applier - Saudi Arabia

AI-powered job application automation tool for Saudi Arabia job market.

## Features

- **Multi-platform Job Search**: Indeed SA, Bayt, LinkedIn SA + direct company career pages (Aramco, SABIC, NEOM, STC, etc.)
- **Smart CV Matching**: AI analyzes your CV and ranks jobs by compatibility score
- **ATS Optimization**: Auto-tailors your CV for each job application
- **Cover Letter Generation**: AI creates personalized cover letters
- **Auto-Worker**: Background job that continuously searches and applies
- **Application Tracking**: Track all applications, statuses, follow-ups
- **PDF CV Export**: Download ATS-optimized CV as PDF
- **Dual AI Support**: Works with Ollama (free, local) or OpenAI API

## Quick Start

### Option 1: One-Click Launch
1. Double-click `LAUNCH.bat` or `JobAutoApplier.vbs`
2. Wait for browser to open automatically
3. Create account and start applying!

### Option 2: Manual Start

```bash
# Backend
cd backend
cp .env.example .env  # Edit .env with your settings
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Requirements

- Python 3.10+
- Node.js 18+
- Ollama (for local AI) - Run `ollama pull llama3.1`

## AI Configuration

Go to **Settings** in the app to switch between:
- **Ollama**: Free, runs locally, private (requires Ollama installed)
- **OpenAI API**: Faster cloud-based AI (requires API key)

## Architecture

- **Backend**: FastAPI + SQLAlchemy (async) + SQLite
- **Frontend**: React + Vite
- **AI**: Ollama (Llama 3.1) or OpenAI GPT

## Project Structure

```
job-auto-applier/
├── backend/
│   ├── api/           # REST endpoints
│   ├── models/        # Database models
│   ├── services/      # Business logic
│   ├── utils/         # Security, helpers
│   └── main.py        # FastAPI app
├── frontend/
│   └── src/
│       ├── pages/     # React pages
│       ├── components/
│       └── api.js     # API client
└── LAUNCH.bat         # One-click launcher
```

## Supported Platforms

### Job Boards
- Indeed Saudi Arabia
- Bayt.com
- LinkedIn Saudi Arabia
- RemoteOK
- Arbeitnow

### Company Career Pages
- Saudi Aramco
- SABIC
- NEOM
- STC
- Red Sea Global
- ACWA Power
- Ma'aden
- Almarai
- Al Rajhi Bank
- Saudi National Bank (SNB)
- ROSHN
- Elm

## License

MIT
