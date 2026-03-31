from secrets import token_urlsafe

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import CreateEndpointResponse
from app.services.storage import save_request

router = APIRouter(tags=["webhook"])


@router.post("/api/create", response_model=CreateEndpointResponse)
def create_endpoint(request: Request) -> dict:
    endpoint_id = token_urlsafe(6)
    return {
        "endpoint_id": endpoint_id,
        "url": str(request.base_url).rstrip("/") + f"/webhook/{endpoint_id}",
    }


@router.api_route(
    "/webhook/{endpoint_id}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
)
async def capture_webhook(
    endpoint_id: str,
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    raw_body = await request.body()
    body_text = raw_body.decode("utf-8", errors="replace")
    headers = dict(request.headers.items())
    query = dict(request.query_params.items())
    client_ip = request.client.host if request.client else ""

    await save_request(
        db=db,
        endpoint_id=endpoint_id,
        method=request.method,
        headers=headers,
        query=query,
        body=body_text,
        client_ip=client_ip,
    )
    return JSONResponse({"status": "captured", "endpoint_id": endpoint_id})
