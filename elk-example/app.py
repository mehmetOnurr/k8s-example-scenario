import logging
import json
import random
import time
from fastapi import FastAPI, HTTPException, Request

app = FastAPI()

# ---- JSON logging ----
logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()

formatter = logging.Formatter(
    json.dumps({
        "timestamp": "%(asctime)s",
        "level": "%(levelname)s",
        "message": "%(message)s",
        "service": "fastapi-elk-lab"
    })
)

handler.setFormatter(formatter)
logger.addHandler(handler)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round(time.time() - start, 3)

    logger.info(json.dumps({
        "event": "request",
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_sec": duration
    }))
    return response


@app.get("/ok")
def ok():
    return {"status": "ok"}


@app.get("/fail")
def fail():
    if random.random() < 0.7:
        logger.error(json.dumps({
            "event": "error",
            "reason": "simulated failure",
            "code": 1234
        }))
        raise HTTPException(status_code=500, detail="Simulated error")
    return {"status": "lucky"}
