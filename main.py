# main.py
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from resolver import resolve_agent, lookup_by_hashid
from models import AgentRecord

app = FastAPI(
    title="AID Resolver API",
    description="去中心化 Agent 发现服务 - 基于 DNS-Native/AID 协议",
    version="0.1.0"
)

# 允许跨域请求（方便前端调试）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AID Resolver API 运行中", "docs": "/docs"}

@app.get("/resolve/{domain}", response_model=AgentRecord)
async def resolve(domain: str):
    """解析指定域名的 Agent 服务信息"""
    try:
        return await resolve_agent(domain)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/lookup", response_model=AgentRecord)
async def lookup(hashid: str = Query(..., description="Agent 的 HashID")):
    """通过 HashID 反向查找 Agent（需要索引数据库）"""
    try:
        return await lookup_by_hashid(hashid)
    except ValueError as e:
        raise HTTPException(status_code=501, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}
