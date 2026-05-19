# resolver.py
import dns.resolver
import httpx
import re

def parse_aid_record(txt_str: str, domain: str) -> dict:
    """解析 AID TXT 记录字段"""
    fields = {}
    # 按分号分割，提取 key=value
    for item in txt_str.split(";"):
        item = item.strip()
        if "=" in item:
            k, v = item.split("=", 1)
            fields[k.strip()] = v.strip()
    
    return {
        "domain": domain,
        "endpoint": fields.get("endpoint"),
        "protocol": fields.get("proto", "a2a"),
        "auth": fields.get("auth", "none"),
        "hashid": fields.get("h"),
        "version": fields.get("aid", "1.2")
    }

async def resolve_agent(domain: str) -> dict:
    query_name = f"_agent.{domain}"
    
    # 方法1：直接 DNS 查询
    try:
        answers = dns.resolver.resolve(query_name, "TXT")
        # 合并所有字符串
        txt_bytes = b''.join(answers[0].strings)
        txt_str = txt_bytes.decode('utf-8', errors='ignore')
        return parse_aid_record(txt_str, domain)
    except Exception:
        pass
    
    # 方法2：备用 DoH 查询（Cloudflare）
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://cloudflare-dns.com/dns-query",
            params={"name": query_name, "type": "TXT"},
            headers={"Accept": "application/dns-json"}
        )
        data = resp.json()
        if "Answer" in data:
            # DoH 返回的数据可能带引号
            txt_str = data["Answer"][0]["data"].strip('"')
            return parse_aid_record(txt_str, domain)
    
    raise ValueError(f"未找到 {domain} 的 Agent 记录（_agent 子域名无 TXT 记录）")

async def lookup_by_hashid(hashid: str) -> dict:
    """
    通过 HashID 反向查找（简化版）
    实际生产环境需要建立 HashID → domain 索引数据库
    这里暂时返回提示
    """
    raise ValueError("HashID 反向查询功能需要索引数据库支持，尚未部署")
