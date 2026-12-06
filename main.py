import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from database import engine, Base
import models
from routers import pdd_ai, auth, questions, exams, videos
from seed_data import seed

# Маалыматтар базасынын таблицаларын түзүү
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ПДД REST API & AI Platform",
    description="Жол кыймылынын эрежелерин (ПДД) үйрөнүү платформасы жана Жол белгилерин таануучу AI модулу",
    version="1.0.0"
)

# CORS орнотуулары
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static папкасы (сүрөттөр үчүн)
STATIC_DIR = "static"
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Роутерлерди кошуу
app.include_router(pdd_ai.router)
app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(exams.router)
app.include_router(videos.router)

@app.get("/", tags=["Негизги"])
def root():
    return {
        "status": "online",
        "message": "ПДД REST API жана AI Платформасы иштеп жатат!",
        "docs_url": "http://127.0.0.1:8000/docs",
        "ai_predict_endpoint": "http://127.0.0.1:8000/pdd/predict/"
    }

if __name__ == "__main__":
    # Базага алгачкы тесттик маалыматтарды толтуруу
    seed()
    # Серверди иштетүү
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
