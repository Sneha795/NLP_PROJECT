@echo off
echo Starting PlacementAI Backend...
cd backend
call venv\Scripts\activate
uvicorn main:app --reload --port 8000
