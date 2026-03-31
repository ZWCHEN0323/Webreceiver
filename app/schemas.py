from datetime import datetime

from pydantic import BaseModel


class CreateEndpointResponse(BaseModel):
    endpoint_id: str
    url: str


class RequestRecordResponse(BaseModel):
    id: str
    endpoint_id: str
    method: str
    headers: dict
    query: dict
    body: str
    created_at: datetime
    client_ip: str

    class Config:
        from_attributes = True
