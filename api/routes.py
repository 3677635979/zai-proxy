import html
from datetime import datetime
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import StreamingResponse, JSONResponse, HTMLResponse
from api.config import get_settings
from api.models import ChatRequest
from api.utils import (
    process_non_streaming_response,
    process_streaming_response,
    get_model_capabilities,
)
from api.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()

ALLOWED_MODELS = get_settings().ALLOWED_MODELS


def extract_access_token(request: Request) -> str:
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Authorization header is missing",
        )

    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Invalid authorization header format. Expected 'Bearer <token>'",
        )

    token = parts[1]
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Access token is empty",
        )

    return token


@router.options("/chat/completions")
async def chat_completions_options():
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
        },
    )


@router.get("/models")
async def list_models():
    return JSONResponse(
        content={
            "object": "list",
            "data": ALLOWED_MODELS,
            "success": True,
        }
    )


@router.get("/models/{model_id}")
async def get_model_details(model_id: str):
    model = next((m for m in ALLOWED_MODELS if m["id"] == model_id), None)
    if model is None:
        raise HTTPException(status_code=404, detail="Model not found")

    capabilities = get_model_capabilities(model_id)
    return JSONResponse(
        content={
            "object": "model",
            "data": {
                **model,
                "capabilities": capabilities,
            },
        }
    )


@router.post("/chat/completions")
async def chat_completions(request: Request, chat_request: ChatRequest):
    logger.info(f"Processing chat completion request for model: {chat_request.model}")

    try:
        access_token = extract_access_token(request)
        logger.debug("Access token validated successfully")
    except HTTPException as exc:
        logger.warning(f"Authentication failed: {exc.detail}")
        raise

    allowed_model_ids = [model["id"] for model in ALLOWED_MODELS]
    if chat_request.model not in allowed_model_ids:
        logger.warning(f"Invalid model requested: {chat_request.model}")
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_model",
                "message": f"Model '{chat_request.model}' is not supported.",
                "allowed_models": allowed_model_ids,
            },
        )

    if not chat_request.messages:
        raise HTTPException(status_code=400, detail="At least one message is required")

    try:
        if chat_request.stream:
            logger.info("Processing streaming response")
            return StreamingResponse(
                process_streaming_response(chat_request, access_token),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "Transfer-Encoding": "chunked",
                    "X-Accel-Buffering": "no",
                },
            )

        logger.info("Processing non-streaming response")
        response = await process_non_streaming_response(chat_request, access_token)
        return JSONResponse(content=response)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error processing chat completion: {exc}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your request",
        )


@router.get("/")
@router.get("/health")
async def health_check():
    return JSONResponse(
        content={"status": "ok", "service": "ZAI Proxy API", "version": "1.0.0"}
    )


@router.get("/ping")
async def ping():
    return JSONResponse(content={"message": "pong"})


@router.get("/ui", response_class=HTMLResponse)
async def interactive_ui():
    model_list = "".join(
        f"<li><strong>{html.escape(model['name'])}</strong><span class='badge'>{html.escape(model['id'])}</span></li>"
        for model in ALLOWED_MODELS
    )

    html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ZAI Proxy API</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 0; padding: 0; background: #f5f5f5; color: #333; }}
        header {{ background: linear-gradient(135deg, #5b86e5, #36d1dc); color: white; padding: 2.5rem 1.5rem; text-align: center; }}
        main {{ padding: 2rem 1.5rem 3rem; max-width: 900px; margin: -2rem auto 0 auto; }}
        section {{ background: white; border-radius: 14px; padding: 2rem; box-shadow: 0 10px 30px rgba(0,0,0,0.08); margin-bottom: 1.75rem; }}
        h1 {{ margin: 0 0 1rem; font-size: 2.2rem; font-weight: 700; }}
        h2 {{ margin-top: 0; font-size: 1.35rem; color: #2c3e50; }}
        p {{ line-height: 1.6; }}
        code {{ background: rgba(53, 131, 238, 0.12); padding: 0.2rem 0.4rem; border-radius: 6px; font-size: 0.95rem; }}
        pre {{ background: #1e293b; color: #e2e8f0; padding: 1.5rem; border-radius: 10px; overflow-x: auto; }}
        pre code {{ background: none; color: inherit; }}
        ul {{ list-style: none; padding: 0; margin: 1rem 0 0; }}
        li {{ padding: 0.75rem 1rem; border-radius: 10px; margin-bottom: 0.6rem; background: #f8faff; display: flex; justify-content: space-between; align-items: center; border: 1px solid rgba(91,134,229,0.15); }}
        .badge {{ background: rgba(54, 209, 220, 0.16); color: #2c7f8c; padding: 0.3rem 0.6rem; border-radius: 999px; font-size: 0.8rem; font-weight: 600; }}
        .endpoint {{ display: inline-block; background: rgba(91,134,229,0.12); color: #2b6cb0; padding: 0.3rem 0.6rem; border-radius: 999px; font-weight: 600; font-size: 0.85rem; margin-bottom: 0.4rem; }}
        .card-grid {{ display: grid; gap: 1.25rem; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }}
        .card {{ border: 1px solid rgba(0,0,0,0.05); border-radius: 12px; padding: 1.5rem; background: #fff; box-shadow: 0 8px 20px rgba(15,23,42,0.06); }}
        footer {{ text-align: center; padding: 2rem 1rem; font-size: 0.9rem; color: #6b7280; }}
        @media (max-width: 600px) {{
            header {{ padding: 2rem 1rem; }}
            main {{ padding: 1.5rem 1rem 2rem; margin-top: -1.5rem; }}
            section {{ padding: 1.5rem; }}
        }}
    </style>
</head>
<body>
    <header>
        <h1>ZAI Proxy API</h1>
        <p>OpenAI 风格的聊天代理，支持多模型、流式响应与高级搜索能力。</p>
    </header>
    <main>
        <section>
            <h2>快速开始</h2>
            <p>将请求发送至 <code>/v1/chat/completions</code>，并在 Header 中携带 <code>Authorization: Bearer &lt;your-token&gt;</code>。</p>
            <div class="card-grid">
                <div class="card">
                    <span class="endpoint">POST /v1/chat/completions</span>
                    <p>与 OpenAI 格式兼容的聊天补全接口，支持流式和非流式响应。</p>
                </div>
                <div class="card">
                    <span class="endpoint">GET /v1/models</span>
                    <p>查看当前可用的模型列表及其能力。</p>
                </div>
                <div class="card">
                    <span class="endpoint">GET /v1/health</span>
                    <p>健康检查端点，快速确认服务状态。</p>
                </div>
            </div>
        </section>
        <section>
            <h2>支持的模型</h2>
            <ul>
                {model_list}
            </ul>
        </section>
        <section>
            <h2>示例请求体</h2>
            <pre><code>{{
  "model": "glm-4.6",
  "messages": [
    {{"role": "user", "content": "你好，介绍一下你的功能"}}
  ],
  "stream": true
}}</code></pre>
        </section>
    </main>
    <footer>
        <p>© {datetime.now().year} ZAI Proxy API · Designed for seamless AI integration.</p>
    </footer>
</body>
</html>"""
    return HTMLResponse(content=html_template)
