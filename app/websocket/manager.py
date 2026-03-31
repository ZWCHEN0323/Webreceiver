from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, endpoint_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[endpoint_id].add(websocket)

    def disconnect(self, endpoint_id: str, websocket: WebSocket) -> None:
        endpoint_connections = self._connections.get(endpoint_id)
        if not endpoint_connections:
            return
        endpoint_connections.discard(websocket)
        if not endpoint_connections:
            self._connections.pop(endpoint_id, None)

    async def broadcast(self, endpoint_id: str, payload: dict) -> None:
        dead_connections: list[WebSocket] = []
        for websocket in self._connections.get(endpoint_id, set()):
            try:
                await websocket.send_json(payload)
            except Exception:
                dead_connections.append(websocket)

        for websocket in dead_connections:
            self.disconnect(endpoint_id, websocket)


manager = ConnectionManager()
