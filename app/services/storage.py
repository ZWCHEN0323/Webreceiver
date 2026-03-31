from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import RequestRecord
from app.websocket.manager import manager

MAX_REQUESTS_PER_ENDPOINT = 100


def _serialize_record(record: RequestRecord) -> dict:
    return {
        "id": record.id,
        "endpoint_id": record.endpoint_id,
        "method": record.method,
        "headers": record.headers,
        "query": record.query,
        "body": record.body,
        "created_at": record.created_at.isoformat(),
        "client_ip": record.client_ip,
    }


async def save_request(
    db: Session,
    endpoint_id: str,
    method: str,
    headers: dict,
    query: dict,
    body: str,
    client_ip: str,
) -> RequestRecord:
    record = RequestRecord(
        endpoint_id=endpoint_id,
        method=method,
        headers=headers,
        query=query,
        body=body,
        created_at=datetime.utcnow(),
        client_ip=client_ip,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    await _prune_old_requests(db, endpoint_id)
    await manager.broadcast(endpoint_id, _serialize_record(record))
    return record


async def _prune_old_requests(db: Session, endpoint_id: str) -> None:
    ids_to_keep_query = (
        select(RequestRecord.id)
        .where(RequestRecord.endpoint_id == endpoint_id)
        .order_by(RequestRecord.created_at.desc())
        .limit(MAX_REQUESTS_PER_ENDPOINT)
    )
    ids_to_keep = [row[0] for row in db.execute(ids_to_keep_query).all()]
    if not ids_to_keep:
        return

    delete_stmt = delete(RequestRecord).where(
        RequestRecord.endpoint_id == endpoint_id,
        RequestRecord.id.not_in(ids_to_keep),
    )
    db.execute(delete_stmt)
    db.commit()
