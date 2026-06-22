"""
main.py — FastAPI Application
Exposes the CrewAI refund agent via REST API and WebSocket.
WebSocket streams real-time agent reasoning logs to the admin dashboard.
"""

import json
import asyncio
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")

print(f"✅ GROQ key: {os.environ.get('GROQ_API_KEY', 'MISSING')[:15]}...")

# Verify key loaded
print(f"✅ GROQ key loaded: {os.getenv('GROQ_API_KEY', 'MISSING')[:10]}...")
from backend.data.models import init_db, SessionLocal, Customer, Order, RefundRequest
from backend.agents.crew import run_refund_crew_async


# ─────────────────────────────────────────────
# App Lifecycle
# ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup."""
    init_db()
    print("✅ Database initialized")
    yield
    print("👋 Shutting down")


app = FastAPI(
    title="RefundAgent API",
    description="AI-powered refund processing agent for ShopNest",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# WebSocket Connection Manager
# ─────────────────────────────────────────────

class ConnectionManager:
    """Manages active WebSocket connections for real-time log streaming."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"🔌 WebSocket connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"🔌 WebSocket disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send a log event to all connected admin dashboard clients."""
        dead = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                dead.append(connection)
        for d in dead:
            self.active_connections.remove(d)


manager = ConnectionManager()


# ─────────────────────────────────────────────
# Request / Response Models
# ─────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    decision: str
    success: bool
    session_id: str


# ─────────────────────────────────────────────
# Chat Endpoint
# ─────────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint. Receives customer message,
    runs the CrewAI pipeline, streams logs via WebSocket,
    and returns the agent's final response.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Broadcast start event to admin dashboard
    await manager.broadcast({
        "type": "request_start",
        "session_id": request.session_id,
        "message": f"📩 New request: {request.message[:80]}...",
        "data": {"customer_message": request.message},
    })

    # Log callback streams each agent step to WebSocket
    async def async_log_callback(event: dict):
        await manager.broadcast({**event, "session_id": request.session_id})

    # We need a sync callback for CrewAI but want async broadcast
    # Use a queue to bridge sync → async
    log_queue = asyncio.Queue()

    def sync_log_callback(event: dict):
        try:
            loop = asyncio.get_event_loop()
            loop.call_soon_threadsafe(log_queue.put_nowait, event)
        except Exception:
            pass

    # Start log forwarder
    async def forward_logs():
        while True:
            try:
                event = await asyncio.wait_for(log_queue.get(), timeout=0.1)
                await manager.broadcast({**event, "session_id": request.session_id})
            except asyncio.TimeoutError:
                continue
            except Exception:
                break

    forwarder_task = asyncio.create_task(forward_logs())

    try:
        # Run CrewAI pipeline
        result = await run_refund_crew_async(
            customer_message=request.message,
            log_callback=sync_log_callback,
        )

        # Let forwarder drain remaining logs
        await asyncio.sleep(0.5)
        forwarder_task.cancel()

        # Broadcast completion
        await manager.broadcast({
            "type": "request_complete",
            "session_id": request.session_id,
            "message": f"🏁 Decision: {result['decision']}",
            "data": {"decision": result["decision"]},
        })

        return ChatResponse(
            response=result["response"],
            decision=result["decision"],
            success=result["success"],
            session_id=request.session_id,
        )

    except Exception as e:
        forwarder_task.cancel()
        await manager.broadcast({
            "type": "error",
            "session_id": request.session_id,
            "message": f"❌ Error: {str(e)}",
        })
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────
# WebSocket Endpoint (Admin Dashboard)
# ─────────────────────────────────────────────

@app.websocket("/ws/logs")
async def websocket_logs(websocket: WebSocket):
    """
    WebSocket endpoint for the admin dashboard.
    Streams real-time agent reasoning logs as JSON events.
    """
    await manager.connect(websocket)
    try:
        await websocket.send_text(json.dumps({
            "type": "connected",
            "message": "✅ Connected to RefundAgent log stream",
        }))
        # Keep connection alive
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ─────────────────────────────────────────────
# Customer / CRM Endpoints
# ─────────────────────────────────────────────

@app.get("/api/customers")
def get_customers():
    """List all customers in the CRM."""
    db = SessionLocal()
    try:
        customers = db.query(Customer).all()
        return [
            {
                "id": c.id,
                "name": c.name,
                "email": c.email,
                "membership_tier": c.membership_tier,
                "refund_count_last_12_months": c.refund_count_last_12_months,
                "is_flagged": c.is_flagged,
            }
            for c in customers
        ]
    finally:
        db.close()


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: int):
    """Get a single customer with their orders and refund requests."""
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        orders = db.query(Order).filter(Order.customer_id == customer_id).all()
        result = {
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "membership_tier": customer.membership_tier,
            "refund_count_last_12_months": customer.refund_count_last_12_months,
            "is_flagged": customer.is_flagged,
            "orders": [],
        }

        for order in orders:
            refunds = db.query(RefundRequest).filter(
                RefundRequest.order_id == order.id
            ).all()
            result["orders"].append({
                "order_number": order.order_number,
                "product_name": order.product_name,
                "product_category": order.product_category,
                "amount": order.amount,
                "delivery_date": order.delivery_date,
                "status": order.status,
                "refund_requests": [
                    {
                        "reason": r.reason,
                        "status": r.status,
                        "refund_amount": r.refund_amount,
                        "requested_at": r.requested_at,
                        "resolved_at": r.resolved_at,
                    }
                    for r in refunds
                ],
            })

        return result
    finally:
        db.close()


@app.get("/api/refunds")
def get_all_refunds():
    """Get all refund requests — for the admin dashboard."""
    db = SessionLocal()
    try:
        refunds = db.query(RefundRequest).all()
        result = []
        for r in refunds:
            order = db.query(Order).filter(Order.id == r.order_id).first()
            customer = db.query(Customer).filter(
                Customer.id == order.customer_id
            ).first() if order else None
            result.append({
                "id": r.id,
                "customer_name": customer.name if customer else "Unknown",
                "order_number": order.order_number if order else "Unknown",
                "product_name": order.product_name if order else "Unknown",
                "amount": order.amount if order else 0,
                "reason": r.reason,
                "status": r.status,
                "refund_amount": r.refund_amount,
                "requested_at": r.requested_at,
                "resolved_at": r.resolved_at,
            })
        return result
    finally:
        db.close()


# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "ok", "service": "RefundAgent API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}