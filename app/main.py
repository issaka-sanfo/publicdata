import logging

from fastapi import FastAPI

from app.adapters.rest.api import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Public Data Collector Service",
    description="Retrieves public financial tax reduction rules via LLMs",
    version="1.0.0",
)

app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "healthy"}
