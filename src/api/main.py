"""
EdgeVision - FastAPI Sunucusu (Production Grade)
"""
import os
from hmac import compare_digest
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi.concurrency import run_in_threadpool

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile, Response, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest, Counter, Histogram

from .model_loader import DetectionModel
from .schemas import PredictionResponse
from .database import PredictionLog, SessionLocal, initialize_database

MODEL_PATH = os.getenv("MODEL_PATH", "models/yolov8n_fp32.onnx")
PRODUCTION = os.getenv("EDGEVISION_ENV", "development").lower() == "production"
API_KEY = os.getenv("API_KEY", "" if PRODUCTION else "edgevision-secret-key")
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_ORIGINS = [origin.strip() for origin in os.getenv("ALLOW_ORIGINS", "").split(",") if origin.strip()]
model = None

# Prometheus Metrikleri
REQUEST_COUNT = Counter("edgevision_requests_total", "Toplam istek sayisi", ["endpoint"])
REQUEST_LATENCY = Histogram("edgevision_request_latency_seconds", "Istek gecikmesi", ["endpoint"])

def verify_api_key(x_api_key: str = Header(...)):
    if not API_KEY or (PRODUCTION and API_KEY == "edgevision-secret-key"):
        raise HTTPException(status_code=503, detail="API anahtarı yapılandırılmadı")
    if not compare_digest(x_api_key.encode("utf-8"), API_KEY.encode("utf-8")):
        raise HTTPException(status_code=403, detail="Gecersiz API Key")

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    engine = await run_in_threadpool(initialize_database)
    try:
        print(f"Model yukleniyor: {MODEL_PATH}")
        model = await run_in_threadpool(DetectionModel, MODEL_PATH)
        print("Model hazir.")
        yield
    finally:
        model = None
        await run_in_threadpool(engine.dispose)

app = FastAPI(title="EdgeVision API", version="1.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["X-API-Key", "Content-Type"],
)

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})

@app.post("/predict", response_model=PredictionResponse, dependencies=[Depends(verify_api_key)])
async def predict(file: UploadFile = File(...)):
    REQUEST_COUNT.labels(endpoint="/predict").inc()
    with REQUEST_LATENCY.labels(endpoint="/predict").time():
        if model is None:
            raise HTTPException(status_code=503, detail="Model yuklenmedi")
        
        if file.size is not None and file.size > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Görsel en fazla 10 MiB olabilir")
        contents = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(contents) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Görsel en fazla 10 MiB olabilir")
        if not contents:
            raise HTTPException(status_code=400, detail="Boş görsel dosyası")
        nparr = np.frombuffer(contents, np.uint8)
        try:
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        except cv2.error as error:
            raise HTTPException(status_code=400, detail="Geçersiz görsel dosyası") from error
        
        if image is None:
            raise HTTPException(status_code=400, detail="Gecersiz goruntu formati")
            
        # Asenkron yapı: Ağır çıkarım işlemini thread pool'a gönder
        detections, inference_ms = await run_in_threadpool(model.predict, image)
        
        h, w = image.shape[:2]
        
        log = PredictionLog(
            model_name=Path(MODEL_PATH).name,
            inference_ms=inference_ms,
            detection_count=len(detections),
            image_width=w,
            image_height=h,
        )
        await run_in_threadpool(write_prediction_log, log)

        return PredictionResponse(
            detections=detections,
            inference_ms=round(inference_ms, 2),
            image_width=w,
            image_height=h,
            model=Path(MODEL_PATH).name,
        )


def write_prediction_log(log: PredictionLog):
    try:
        with SessionLocal() as session:
            session.add(log)
            session.commit()
    except Exception as error:
        print(f"DB Log Hatasi: {error}")
