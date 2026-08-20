from fastapi import FastAPI

from .database import Base, engine
from .routers import tasks, auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TaskFlow",
    description="Distributed task orchestration & workflow automation platform",
    version="1.0.0",
)

app.include_router(auth_router.router)
app.include_router(tasks.router)


@app.get("/health")
def health():
    return {"status": "ok"}
