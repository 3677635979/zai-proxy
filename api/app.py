from fastapi import FastAPI, Request, status
from starlette.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.exceptions import RequestValidationError
from api.logger import setup_logger
from api.routes import router
from api.config import get_settings

settings = get_settings()
logger = setup_logger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="ZAI Proxy API",
        description="OpenAI-compatible API proxy for accessing ZAI models with advanced features including web search, streaming, and multimodal support",
        version="1.0.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        contact={
            "name": "ZAI Proxy API",
            "url": "https://github.com/your-repo",
        },
        license_info={
            "name": "License",
            "url": "https://opensource.org/licenses/MIT",
        },
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    if not settings.DEBUG:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["*"],
        )

    app.include_router(router, prefix="/v1")

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle validation errors with detailed messages"""
        logger.warning(f"Validation error: {exc.errors()}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": {
                    "type": "validation_error",
                    "message": "Invalid request parameters",
                    "details": exc.errors(),
                }
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """Handle all uncaught exceptions"""
        logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "type": "internal_error",
                    "message": "An internal server error occurred",
                    "detail": str(exc) if settings.DEBUG else None,
                }
            },
        )

    @app.on_event("startup")
    async def startup_event():
        """Log startup information"""
        logger.info("=" * 60)
        logger.info(f"Starting ZAI Proxy API v1.0.0")
        logger.info(f"Debug mode: {settings.DEBUG}")
        logger.info(f"Proxy URL: {settings.PROXY_URL}")
        logger.info(f"Request timeout: {settings.REQUEST_TIMEOUT}s")
        logger.info(f"Available models: {len(settings.ALLOWED_MODELS)}")
        logger.info("=" * 60)

    @app.on_event("shutdown")
    async def shutdown_event():
        """Log shutdown information"""
        logger.info("Shutting down ZAI Proxy API")

    return app


app = create_app()
