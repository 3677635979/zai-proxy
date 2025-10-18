from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from api.logger import setup_logger
from api.routes import router
from api.config import get_settings

BASE_DIR = Path(__file__).resolve().parent

settings = get_settings()
logger = setup_logger(__name__)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def create_app() -> FastAPI:
    app = FastAPI(
        title="ZAI Proxy API",
        description="ZAI Proxy API for accessing ZAI models",
        version="1.0.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
    )

    # 配置中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 移除 GZip 中间件
    # app.add_middleware(GZipMiddleware, minimum_size=1000)

    # 添加可信主机中间件
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["*"]  # 在生产环境中应该限制允许的主机
    )

    # 挂载静态文件
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    # 添加路由
    app.include_router(router, prefix="/v1")

    @app.get("/", response_class=HTMLResponse)
    async def web_interface(request: Request):
        """提供Web UI界面"""
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "models": settings.ALLOWED_MODELS,
                "debug": settings.DEBUG,
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"An error occurred: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "message": "An internal server error occurred.",
                "detail": str(exc) if settings.DEBUG else None,
            },
        )

    return app


app = create_app()
