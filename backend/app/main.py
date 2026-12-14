from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.database import check_database

app = FastAPI(title="EduCentral")


@app.get("/api/v1/health", responses={503: {"description": "PostgreSQL no disponible"}})
def health() -> dict[str, str]:
    try:
        check_database()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="PostgreSQL no disponible") from exc
    return {"status": "ok"}
