from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RequestRecord
from app.schemas import RequestRecordResponse

router = APIRouter(prefix="/api", tags=["inspect"])


@router.get("/inspect/{endpoint_id}", response_model=list[RequestRecordResponse])
def get_requests(endpoint_id: str, db: Session = Depends(get_db)) -> list[RequestRecord]:
    query = (
        select(RequestRecord)
        .where(RequestRecord.endpoint_id == endpoint_id)
        .order_by(RequestRecord.created_at.desc())
    )
    return list(db.scalars(query).all())


@router.delete("/endpoint/{endpoint_id}")
def delete_endpoint(endpoint_id: str, db: Session = Depends(get_db)) -> dict:
    db.execute(delete(RequestRecord).where(RequestRecord.endpoint_id == endpoint_id))
    db.commit()
    return {"deleted": True, "endpoint_id": endpoint_id}
