@echo off
echo Starting Stock News Impact Analyzer...

echo Starting Backend (FastAPI)...
cd backend
start cmd /k ".\venv\Scripts\activate && uvicorn main:app --reload --port 8000"

cd ..
echo Starting Frontend (Next.js)...
cd frontend
start cmd /k "npm run dev"

echo All services started! Opening browser...
timeout /t 3
start http://localhost:3000
