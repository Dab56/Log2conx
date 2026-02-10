import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Optional, Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend")

app = FastAPI()

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.tcp_tasks: Dict[str, asyncio.Task] = {}
        self.tcp_status: Dict[str, str] = {"conn1": "disconnected", "conn2": "disconnected"}

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        # Send initial status
        await websocket.send_json({"type": "status", "data": self.tcp_status})

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")

manager = ConnectionManager()

async def tcp_client_task(conn_id: str, host: str, port: int):
    """Task to manage a single TCP connection."""
    manager.tcp_status[conn_id] = "connecting"
    await manager.broadcast({"type": "status", "data": manager.tcp_status})
    
    try:
        reader, writer = await asyncio.open_connection(host, port)
        manager.tcp_status[conn_id] = "connected"
        await manager.broadcast({"type": "status", "data": manager.tcp_status})
        
        logger.info(f"{conn_id} connected to {host}:{port}")
        
        while True:
            data = await reader.read(1024)
            if not data:
                break
            
            # Send received data to all WebSocket clients
            timestamp = datetime.now().isoformat()
            # Send as hex string to avoid encoding issues; frontend will handle display
            await manager.broadcast({
                "type": "data",
                "conn_id": conn_id,
                "timestamp": timestamp,
                "data": data.hex()
            })
            
    except Exception as e:
        logger.error(f"TCP error on {conn_id}: {e}")
    finally:
        manager.tcp_status[conn_id] = "disconnected"
        await manager.broadcast({"type": "status", "data": manager.tcp_status})
        logger.info(f"{conn_id} disconnected")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Wait for commands from frontend
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "start":
                conn_id = message["conn_id"]
                host = message["host"]
                port = int(message["port"])
                
                # Stop existing task if any
                if conn_id in manager.tcp_tasks:
                    manager.tcp_tasks[conn_id].cancel()
                
                # Start new TCP task
                manager.tcp_tasks[conn_id] = asyncio.create_task(
                    tcp_client_task(conn_id, host, port)
                )
                
            elif message["type"] == "stop":
                conn_id = message["conn_id"]
                if conn_id in manager.tcp_tasks:
                    manager.tcp_tasks[conn_id].cancel()
                    del manager.tcp_tasks[conn_id]
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
