from datetime import datetime
import json
import time
from typing import Any, Dict, Optional
import uuid
import httpx
from fastapi import HTTPException

from api.config import get_settings
from api.models import ChatRequest
from api.logger import setup_logger
from api.signature_generator import generate_signature

logger = setup_logger(__name__)

settings = get_settings()
BASE_URL = settings.PROXY_URL


def create_chat_completion_data(
    content: str,
    model: str,
    timestamp: int,
    phase: str,
    usage: Optional[dict] = None,
    finish_reason: Optional[str] = None,
) -> Dict[str, Any]:
    if phase == "answer":
        finish_reason = None
        delta = {"content": content, "role": "assistant"}
    elif phase == "thinking":
        finish_reason = None
        delta = {"reasoning_content": content, "role": "assistant"}
    elif phase == "other":
        finish_reason = finish_reason
        delta = {"content": content, "role": "assistant"}
    elif phase == "tool_call":
        finish_reason = None
        delta = {"content": content, "role": "assistant"}

    return {
        "id": f"chatcmpl-{uuid.uuid4()}",
        "object": "chat.completion.chunk",
        "created": timestamp,
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": delta,
                "finish_reason": finish_reason,
            }
        ],
        "usage": None if usage is None else usage,
    }


def message_to_dict(message):
    if isinstance(message.content, str):
        return {"role": message.role, "content": message.content}
    elif isinstance(message.content, list) and len(message.content) == 2:
        return {
            "role": message.role,
            "content": message.content[0]["text"],
            "data": {
                "imageBase64": message.content[1]["image_url"]["url"],
                "fileText": "",
                "title": "snapshoot",
            },
        }
    else:
        return {"role": message.role, "content": message.content}


def _extract_content_for_signature(messages: list[dict[str, Any]]) -> str:
    if not messages:
        return ""
    content = messages[-1].get("content", "")
    if isinstance(content, str):
        return content
    return json.dumps(content, ensure_ascii=False)


def getfeatures(model: str) -> Dict[str, bool]:

    features = {
        "image_generation": False,
        "web_search": False,
        "auto_web_search": False,
        "preview_mode": False,
        "flags": [],
        "enable_thinking": True,
    }

    mcp_servers = []
    if model in ["glm-4.6-search", "glm-4.6-advanced-search"]:
        features["web_search"] = True
        features["auto_web_search"] = True
        features["preview_mode"] = True
    if model == "glm-4.6-nothinking":
        features["enable_thinking"] = False
    if model == "glm-4.6-advanced-search":
        mcp_servers = [
            "advanced-search",
        ]
    dict = {}
    dict["features"] = features
    dict["mcp_servers"] = mcp_servers
    return dict


async def process_streaming_response(request: ChatRequest, access_token: str):
    try:
        mapped_model = settings.map_model(request.model)
    except ValueError as e:
        logger.error(f"Model mapping error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    zai_data = {
        "stream": True,
        "model": mapped_model,
        "messages": [message_to_dict(msg) for msg in request.messages],
        "chat_id": str(uuid.uuid4()),
        "id": str(uuid.uuid4()),
    }

    features_dict = getfeatures(request.model)
    zai_data["features"] = features_dict["features"]
    if len(features_dict["mcp_servers"]) > 0:
        zai_data["mcp_servers"] = features_dict["mcp_servers"]

    params = {
        "requestId": str(uuid.uuid4()),
        "timestamp": str(int(time.time() * 1000)),
        "user_id": str(uuid.uuid4()),
    }

    e = "requestId,{request_id},timestamp,{timestamp},user_id,{user_id}".format(
        request_id=params["requestId"],
        timestamp=int(params["timestamp"]),
        user_id=params["user_id"],
    )

    t = _extract_content_for_signature(zai_data["messages"])
    signature_data = generate_signature(e, t)
    params["signature_timestamp"] = str(signature_data["timestamp"])
    headers = settings.build_headers(access_token, signature_data["signature"])
    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        try:
            async with client.stream(
                "POST",
                f"{BASE_URL}/api/chat/completions",
                headers=headers,
                params=params,
                json=zai_data,
                timeout=settings.REQUEST_TIMEOUT,
            ) as response:
                response.raise_for_status()
                timestamp = int(datetime.now().timestamp())
                async for line in response.aiter_lines():

                    if line:
                        # print(line)
                        if line.startswith("data:"):
                            json_str = line[6:]  # 去掉 "data: " 前缀
                            json_object = json.loads(json_str)
                            if json_object.get("data", {}).get("phase") == "thinking":
                                if json_object.get("data").get(
                                    "delta_content"
                                ) and "</summary>\n" in json_object.get("data").get(
                                    "delta_content"
                                ):
                                    content = (
                                        json_object.get("data")
                                        .get("delta_content", "")
                                        .split("</summary>\n")[-1]
                                    )
                                else:
                                    content = json_object.get("data").get(
                                        "delta_content", ""
                                    )
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'thinking'))}\n\n"
                            elif json_object.get("data", {}).get("phase") == "answer":
                                if json_object.get("data").get(
                                    "edit_content"
                                ) and "</summary>\n" in json_object.get("data").get(
                                    "edit_content"
                                ):
                                    content = (
                                        json_object.get("data")
                                        .get("edit_content", "")
                                        .split("</details>")[-1]
                                    )
                                elif json_object.get("data").get("delta_content"):
                                    content = json_object.get("data").get(
                                        "delta_content"
                                    )
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'answer'))}\n\n"
                            elif json_object.get("data", {}).get("phase") == "other":
                                usage = json_object.get("data").get("usage", {})
                                content = json_object.get("data").get(
                                    "delta_content", ""
                                )
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'other', usage, 'stop'))}\n\n"
                            # elif json_object.get("data", {}).get("phase") == "tool_call":
                            #     content = json_object.get("data").get(
                            #         "edit_content", ""
                            #     )
                            #     yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'tool_call'))}\n\n"
                            elif json_object.get("data", {}).get("phase") == "done":
                                yield "data: [DONE]\n\n"
                                break

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred: {e}")
            status_code = e.response.status_code if e.response else 500
            detail = e.response.text if e.response else str(e)
            raise HTTPException(status_code=status_code, detail=detail)
        except httpx.RequestError as e:
            logger.error(f"Error occurred during request: {e}")
            raise HTTPException(status_code=502, detail="Upstream request failed")


async def process_non_streaming_response(request: ChatRequest, access_token: str):
    try:
        mapped_model = settings.map_model(request.model)
    except ValueError as e:
        logger.error(f"Model mapping error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    zai_data = {
        "stream": False,
        "model": mapped_model,
        "messages": [message_to_dict(msg) for msg in request.messages],
        "chat_id": str(uuid.uuid4()),
        "id": str(uuid.uuid4()),
    }

    features_dict = getfeatures(request.model)
    zai_data["features"] = features_dict["features"]
    if len(features_dict["mcp_servers"]) > 0:
        zai_data["mcp_servers"] = features_dict["mcp_servers"]

    params = {
        "requestId": str(uuid.uuid4()),
        "timestamp": str(int(time.time() * 1000)),
        "user_id": str(uuid.uuid4()),
    }

    e = "requestId,{request_id},timestamp,{timestamp},user_id,{user_id}".format(
        request_id=params["requestId"],
        timestamp=int(params["timestamp"]),
        user_id=params["user_id"],
    )

    t = _extract_content_for_signature(zai_data["messages"])
    signature_data = generate_signature(e, t)
    params["signature_timestamp"] = str(signature_data["timestamp"])
    headers = settings.build_headers(access_token, signature_data["signature"])

    full_response = ""
    async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
        async with client.stream(
            method="POST",
            url=f"{BASE_URL}/api/chat/completions",
            headers=headers,
            params=params,
            json=zai_data,
            timeout=settings.REQUEST_TIMEOUT,
        ) as response:
            response.raise_for_status()
            async for chunk in response.aiter_text():
                full_response += chunk
    return {
        "id": f"chatcmpl-{uuid.uuid4()}",
        "object": "chat.completion",
        "created": int(datetime.now().timestamp()),
        "model": request.model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": full_response},
                "finish_reason": "stop",
            }
        ],
        "usage": None,
    }
