from datetime import datetime
import json
import time
from typing import Any, Dict, Optional, List
import uuid
import httpx

from api.config import get_settings
from api.models import ChatRequest
from api.logger import setup_logger
from api.signature_generator import generate_signature

logger = setup_logger(__name__)

settings = get_settings()
BASE_URL = settings.PROXY_URL

DEFAULT_FEATURES = {
    "image_generation": False,
    "web_search": False,
    "auto_web_search": False,
    "preview_mode": False,
    "flags": [],
    "enable_thinking": True,
}

SEARCH_MODELS = {"glm-4.6-search", "glm-4.6-advanced-search"}
ADVANCED_SEARCH_MODELS = {"glm-4.6-advanced-search"}
NO_THINKING_MODELS = {"glm-4.6-nothinking"}
GENERATION_PARAMETERS = (
    "temperature",
    "top_p",
    "max_tokens",
    "presence_penalty",
    "frequency_penalty",
    "n",
    "stop",
    "user",
)


def create_chat_completion_data(
    content: str,
    model: str,
    timestamp: int,
    phase: str,
    usage: Optional[dict] = None,
    finish_reason: Optional[str] = None,
) -> Dict[str, Any]:
    if phase == "answer":
        delta = {"content": content, "role": "assistant"}
    elif phase == "thinking":
        delta = {"reasoning_content": content, "role": "assistant"}
    elif phase == "tool_call":
        delta = {"content": content, "role": "assistant"}
    else:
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
        "usage": usage,
    }


def message_to_dict(message) -> Dict[str, Any]:
    content = message.content

    if isinstance(content, str):
        return {"role": message.role, "content": content}

    if isinstance(content, list):
        text_segments: List[str] = []
        data_payload: Dict[str, Any] = {}

        for item in content:
            if not isinstance(item, dict):
                continue

            item_type = item.get("type")
            if item_type == "text" or "text" in item:
                text_value = item.get("text") or item.get("value") or ""
                if text_value:
                    text_segments.append(text_value)

            if item_type == "image_url" or "image_url" in item:
                image_info = item.get("image_url") or item
                image_url = ""
                if isinstance(image_info, dict):
                    image_url = image_info.get("url", "")
                elif image_info:
                    image_url = str(image_info)

                if image_url:
                    data_payload = {
                        "imageBase64": image_url,
                        "fileText": "",
                        "title": "image",
                    }

        text_content = "\n\n".join(segment for segment in text_segments if segment).strip()
        message_dict: Dict[str, Any] = {"role": message.role, "content": text_content or ""}

        if data_payload:
            message_dict["data"] = data_payload

        return message_dict

    return {"role": message.role, "content": str(content)}


def get_model_capabilities(model: str) -> Dict[str, Any]:
    features = DEFAULT_FEATURES.copy()
    mcp_servers: List[str] = []

    if model in SEARCH_MODELS:
        features["web_search"] = True
        features["auto_web_search"] = True
        features["preview_mode"] = True

    if model in NO_THINKING_MODELS:
        features["enable_thinking"] = False

    if model in ADVANCED_SEARCH_MODELS:
        mcp_servers = ["advanced-search"]

    return {"features": features, "mcp_servers": mcp_servers}


def build_request_headers(access_token: str, signature: str) -> Dict[str, str]:
    headers = settings.HEADERS.copy()
    headers["Authorization"] = f"Bearer {access_token}"
    headers["X-Signature"] = signature
    return headers


def resolve_model_name(model: str) -> str:
    return settings.MODELS_MAPPING.get(model, model)


def extract_content_from_chunk(json_object: Dict[str, Any], phase: str) -> str:
    data = json_object.get("data", {})

    if phase == "thinking":
        delta_content = data.get("delta_content", "")
        if delta_content and "</summary>\n" in delta_content:
            return delta_content.split("</summary>\n")[-1]
        return delta_content

    if phase == "answer":
        edit_content = data.get("edit_content", "")
        if edit_content and "</summary>\n" in edit_content:
            return edit_content.split("</details>")[-1]
        return data.get("delta_content", "")

    if phase == "other":
        return data.get("delta_content", "")

    if phase == "tool_call":
        return data.get("delta_content", "")

    return ""


def apply_generation_parameters(zai_data: Dict[str, Any], request: ChatRequest) -> None:
    for param in GENERATION_PARAMETERS:
        value = getattr(request, param, None)
        if value is None:
            continue
        if param == "stop" and value == []:
            continue
        zai_data[param] = value


async def process_streaming_response(request: ChatRequest, access_token: str):
    resolved_model = resolve_model_name(request.model)
    capabilities = get_model_capabilities(request.model)

    zai_data: Dict[str, Any] = {
        "stream": True,
        "model": resolved_model,
        "messages": [message_to_dict(msg) for msg in request.messages],
        "chat_id": str(uuid.uuid4()),
        "id": str(uuid.uuid4()),
        "features": capabilities["features"],
    }

    if capabilities["mcp_servers"]:
        zai_data["mcp_servers"] = capabilities["mcp_servers"]

    apply_generation_parameters(zai_data, request)

    params = {
        "requestId": str(uuid.uuid4()),
        "timestamp": str(int(time.time() * 1000)),
        "user_id": str(uuid.uuid4()),
    }

    signature_input = "requestId,{request_id},timestamp,{timestamp},user_id,{user_id}".format(
        request_id=params["requestId"],
        timestamp=int(params["timestamp"]),
        user_id=params["user_id"],
    )

    last_message_content = zai_data["messages"][-1]["content"]
    signature_data = generate_signature(signature_input, last_message_content)
    params["signature_timestamp"] = str(signature_data["timestamp"])

    headers = build_request_headers(access_token, signature_data["signature"])
    timeout = httpx.Timeout(settings.REQUEST_TIMEOUT, connect=10.0)

    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            async with client.stream(
                "POST",
                f"{BASE_URL}/api/chat/completions",
                headers=headers,
                params=params,
                json=zai_data,
            ) as response:
                response.raise_for_status()
                timestamp = int(datetime.now().timestamp())

                async for line in response.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue

                    json_str = line[6:].strip()
                    if not json_str:
                        continue

                    try:
                        json_object = json.loads(json_str)
                        phase = json_object.get("data", {}).get("phase")

                        if phase == "thinking":
                            content = extract_content_from_chunk(json_object, "thinking")
                            if content:
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'thinking'))}\n\n"

                        elif phase == "answer":
                            content = extract_content_from_chunk(json_object, "answer")
                            if content:
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'answer'))}\n\n"

                        elif phase == "other":
                            usage = json_object.get("data", {}).get("usage", {})
                            content = extract_content_from_chunk(json_object, "other")
                            yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'other', usage, 'stop'))}\n\n"

                        elif phase == "tool_call":
                            content = extract_content_from_chunk(json_object, "tool_call")
                            if content:
                                yield f"data: {json.dumps(create_chat_completion_data(content, request.model, timestamp, 'tool_call'))}\n\n"

                        elif phase == "done":
                            yield "data: [DONE]\n\n"
                            break

                    except json.JSONDecodeError as exc:
                        logger.warning(f"Failed to parse JSON chunk: {exc}")
                        continue

        except httpx.HTTPStatusError as exc:
            logger.error(f"HTTP error occurred: {exc.response.status_code} - {exc.response.text}")
            error_data = create_chat_completion_data(
                f"Error: {exc.response.status_code}",
                request.model,
                int(datetime.now().timestamp()),
                "other",
                None,
                "error",
            )
            yield f"data: {json.dumps(error_data)}\n\n"
            yield "data: [DONE]\n\n"
        except httpx.RequestError as exc:
            logger.error(f"Request error occurred: {exc}")
            error_data = create_chat_completion_data(
                f"Request failed: {exc}",
                request.model,
                int(datetime.now().timestamp()),
                "other",
                None,
                "error",
            )
            yield f"data: {json.dumps(error_data)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            logger.error(f"Unexpected error in streaming response: {exc}", exc_info=True)
            error_data = create_chat_completion_data(
                "An unexpected error occurred",
                request.model,
                int(datetime.now().timestamp()),
                "other",
                None,
                "error",
            )
            yield f"data: {json.dumps(error_data)}\n\n"
            yield "data: [DONE]\n\n"


async def process_non_streaming_response(request: ChatRequest, access_token: str) -> Dict[str, Any]:
    resolved_model = resolve_model_name(request.model)
    capabilities = get_model_capabilities(request.model)

    zai_data: Dict[str, Any] = {
        "stream": False,
        "model": resolved_model,
        "messages": [message_to_dict(msg) for msg in request.messages],
        "features": capabilities["features"],
        "chat_id": str(uuid.uuid4()),
        "id": str(uuid.uuid4()),
    }

    if capabilities["mcp_servers"]:
        zai_data["mcp_servers"] = capabilities["mcp_servers"]

    apply_generation_parameters(zai_data, request)

    params = {
        "requestId": str(uuid.uuid4()),
        "timestamp": str(int(time.time() * 1000)),
        "user_id": str(uuid.uuid4()),
    }

    signature_input = "requestId,{request_id},timestamp,{timestamp},user_id,{user_id}".format(
        request_id=params["requestId"],
        timestamp=int(params["timestamp"]),
        user_id=params["user_id"],
    )

    last_message_content = zai_data["messages"][-1]["content"]
    signature_data = generate_signature(signature_input, last_message_content)
    params["signature_timestamp"] = str(signature_data["timestamp"])

    headers = build_request_headers(access_token, signature_data["signature"])
    timeout = httpx.Timeout(settings.REQUEST_TIMEOUT, connect=10.0)

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{BASE_URL}/api/chat/completions",
                headers=headers,
                params=params,
                json=zai_data,
            )
            response.raise_for_status()

            content = ""
            usage: Optional[Dict[str, Any]] = None

            try:
                response_data = response.json()
            except ValueError:
                response_text = response.text.strip()
                content = response_text
                response_data = None
            else:
                if isinstance(response_data, dict):
                    usage = response_data.get("usage")
                    content = response_data.get("content", "")
                    if not content:
                        data_payload = response_data.get("data", {})
                        if isinstance(data_payload, dict):
                            content = data_payload.get("content", "") or data_payload.get("delta_content", "")
                    if not content:
                        choices = response_data.get("choices")
                        if isinstance(choices, list) and choices:
                            first_choice = choices[0]
                            if isinstance(first_choice, dict):
                                message_payload = first_choice.get("message") or {}
                                if isinstance(message_payload, dict):
                                    content = message_payload.get("content", "")
                                if not content:
                                    delta_payload = first_choice.get("delta")
                                    if isinstance(delta_payload, dict):
                                        content = delta_payload.get("content", "")
                else:
                    content = str(response_data)

            if not content:
                content = response.text.strip()

            return {
                "id": f"chatcmpl-{uuid.uuid4()}",
                "object": "chat.completion",
                "created": int(datetime.now().timestamp()),
                "model": request.model,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": content},
                        "finish_reason": "stop",
                    }
                ],
                "usage": usage,
            }

    except httpx.HTTPStatusError as exc:
        logger.error(f"HTTP error in non-streaming request: {exc.response.status_code} - {exc.response.text}")
        raise
    except httpx.RequestError as exc:
        logger.error(f"Request error in non-streaming request: {exc}")
        raise
    except Exception as exc:
        logger.error(f"Unexpected error in non-streaming response: {exc}", exc_info=True)
        raise
