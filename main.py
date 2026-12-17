"""REST API прогноза времени курьерской доставки."""
import logging
import time
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from validation import Order, BatchRequest, Prediction, BatchPrediction

MODEL_PATH = Path(__file__).resolve().parent / "models" / "delivery_model.joblib"
model = joblib.load(MODEL_PATH)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("delivery_api")
app = FastAPI(title="Сервис прогноза времени доставки", version="1.0")


@app.middleware("http")
async def log_request(request: Request, call_next):
    started = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        elapsed_ms = (time.perf_counter() - started) * 1000
        logger.info("%s %s status=%d latency_ms=%.2f",
                    request.method, request.url.path, status, elapsed_ms)


def predict_orders(orders: list[Order]) -> list[Prediction]:
    data = pd.DataFrame([order.model_dump(exclude={"order_id"}) for order in orders])
    minutes = model.predict(data)
    return [
        Prediction(order_id=order.order_id, predicted_minutes=round(float(value), 2))
        for order, value in zip(orders, minutes)
    ]


@app.post("/predict", response_model=Prediction)
def predict(order: Order):
    return predict_orders([order])[0]


@app.post("/predict/batch", response_model=BatchPrediction)
def predict_batch(request: BatchRequest):
    results = predict_orders(request.orders)
    return BatchPrediction(predictions=results, count=len(results))
