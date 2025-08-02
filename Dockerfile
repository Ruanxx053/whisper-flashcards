FROM python:3.10-slim
WORKDIR /app
COPY backend/ ./backend/
RUN pip install fastapi uvicorn yt-dlp genanki openai
CMD ["uvicorn", "backend/main:app", "--host", "0.0.0.0", "--port", "8000"] 