import os
import uuid
import asyncio
import json
import jwt
import bcrypt
from datetime import datetime, timedelta
from fastapi import FastAPI, WebSocket, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from db import init_db, get_pool
from azure_scanner import list_resource_groups, scan_resources
from ai_analyzer import analyze_resources

load_dotenv()
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

JWT_SECRET = os.getenv("JWT_SECRET")
ws_connections = {}

class AuthBody(BaseModel):
    email: str
    password: str

class AnalyzeBody(BaseModel):
    resource_group: str

def create_token(user_id: int):
    return jwt.encode({"sub": str(user_id), "exp": datetime.utcnow() + timedelta(hours=24)}, JWT_SECRET, algorithm="HS256")

async def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing token")
    try:
        payload = jwt.decode(authorization[7:], JWT_SECRET, algorithms=["HS256"])
        return int(payload["sub"])
    except Exception:
        raise HTTPException(401, "Invalid token")

@app.on_event("startup")
async def startup():
    await init_db()

@app.post("/api/auth/signup")
async def signup(body: AuthBody):
    pool = await get_pool()
    async with pool.acquire() as conn:
        existing = await conn.fetchrow("SELECT id FROM users WHERE email=$1", body.email)
        if existing:
            raise HTTPException(400, "Email exists")
        hashed = bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()
        user_id = await conn.fetchval(
            "INSERT INTO users (email, password_hash) VALUES ($1,$2) RETURNING id",
            body.email, hashed
        )
    return {"access_token": create_token(user_id), "token_type": "bearer"}

@app.post("/api/auth/login")
async def login(body: AuthBody):
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT id, password_hash FROM users WHERE email=$1", body.email)
        if not row or not bcrypt.checkpw(body.password.encode(), row["password_hash"].encode()):
            raise HTTPException(401, "Invalid credentials")
    return {"access_token": create_token(row["id"]), "token_type": "bearer"}

@app.get("/api/resource-groups")
async def get_rgs(user_id: int = Depends(get_current_user)):
    return await list_resource_groups()

@app.post("/api/analyze")
async def start_analyze(body: AnalyzeBody, user_id: int = Depends(get_current_user)):
    analysis_id = str(uuid.uuid4())
    asyncio.create_task(process_analysis(analysis_id, user_id, body.resource_group))
    return {"analysis_id": analysis_id, "status": "started"}

async def process_analysis(analysis_id: str, user_id: int, rg: str):
    await asyncio.sleep(1)  # Wait for WS to connect
    async def send(msg):
        if analysis_id in ws_connections:
            try:
                await ws_connections[analysis_id].send_text(msg)
            except Exception:
                pass
    try:            
        await send("Fetching resource groups...")
        await send(f"Scanning resources in {rg}...")
        resources = await scan_resources(rg)
        await send("Analyzing costs with AI...")
        result = await analyze_resources(resources, rg)
        await send("Storing results...")

        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO analyses (user_id, resource_group, resources_scanned, issues_found, estimated_savings, analysis_result, status)
                VALUES ($1,$2,$3,$4,$5,$6,$7)""",
                user_id, rg, len(resources), result.get("issues_count", 0),
                result.get("estimated_savings", ""), json.dumps(result), "completed"
            )
        await send("Analysis complete")
    except Exception as e:
        await send(f"Error: {str(e)}")

@app.websocket("/ws/progress/{analysis_id}")
async def ws_progress(websocket: WebSocket, analysis_id: str):
    await websocket.accept()
    ws_connections[analysis_id] = websocket
    try:
        while True:
            await asyncio.sleep(10)
    except Exception:
        pass
    finally:
        ws_connections.pop(analysis_id, None)

@app.get("/api/history")
async def get_history(user_id: int = Depends(get_current_user)):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """SELECT id, resource_group, resources_scanned, issues_found, estimated_savings, analysis_result, created_at
               FROM analyses WHERE user_id=$1 ORDER BY created_at DESC""",
            user_id
        )
    return [dict(r) for r in rows]