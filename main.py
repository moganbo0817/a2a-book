import json
from uuid import uuid4

from fastapi import FastAPI, Request

app = FastAPI()

AGENT_CARD = {
    "name": "hello-agent",
    "description": "挨拶を返すシンプルなエージェント",
    "version": "0.1.0",
    "supportedInterfaces": [
        {
        "url": "http://localhost:8000/",
        "protocolBinding": "JSONRPC",
        "protocolVersion": "1.0"
        }
    ],
    "capabilities": {},
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain"],
    "skills":[
        {
            "id":"hello",
            "name":"Hello Skill",
            "description": "送られたメッセージに対してあいさつを返します",
            "tags": ["hello", "greeting"]
        }
    ]
}

@app.get("/.well-known/agent-card.json")
async def get_agent_card():
    return AGENT_CARD

def jsonrpc_error(request_id, code, message):
    return {
        "jsonrpc":"2.0",
        "id":request_id,
        "error":{"code":code, "message":message}
    }

def is_valid_id(value):
    return isinstance(value,(str,int)) and not isinstance(value,bool)

def is_valid_message(message):
    if not isinstance(message, dict) or message.get("role") != "ROLE_USER":
        return False
    if not isinstance(message.get("messageId"), str) or not message["messageId"]:
        return False
    for field in ("contextId", "taskId"):
        if field in message and (
            not isinstance(message[field],str) or not message[field]
        ):
            return False
    parts = message.get("parts")
    return isinstance(parts,list) and bool(parts) and all(
        isinstance(part,dict)
        and sum(key in part for key in ("text", "raw", "url","data")) ==1
        for part in parts
    )
    
@app.post("/")
async def handle_jsonrpc(request: Request):
    try:
        body = await request.json()
    except json.JSONDecodeError:
        return jsonrpc_error(None, -32700, "Parse error")

    candidate_id = body.get("id") if isinstance(body, dict) else None
    request_id = candidate_id if is_valid_id(candidate_id) else None

    if (
        not isinstance(body, dict)
        or body.get("jsonrpc") != "2.0"
        or not isinstance(body.get("method"), str)
        or "id" not in body
        or request_id is None
    ):
        return jsonrpc_error(request_id, -32600, "Invalid Request")

    method = body["method"]
    params = body.get("params", {})
    if not isinstance(params, dict):
        return jsonrpc_error(request_id, -32602, "Invalid params")

    a2a_version = request.headers.get("A2A-Version") or "0.3"
    if a2a_version != "1.0":
        return jsonrpc_error(
            request_id,
            -32009,
            f"Version not supported: {a2a_version}",
        )

    if method != "SendMessage":
        return jsonrpc_error(request_id, -32601, f"Method not found: {method}")

    message = params.get("message")
    if not is_valid_message(message):
        return jsonrpc_error(request_id, -32602, "Invalid params")
    if "taskId" in message:
        return jsonrpc_error(request_id, -32001, "Task not found")

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "task": {
                "id": str(uuid4()),
                "contextId": message.get("contextId") or str(uuid4()),
                "status": {"state": "TASK_STATE_COMPLETED"},
                "artifacts": [
                    {
                        "artifactId": "artifact-1",
                        "name": "greeting",
                        "parts": [
                            {"text": "こんにちは！A2A v1 の SendMessage デモです。"}
                        ],
                    }
                ],
            }
        },
    }