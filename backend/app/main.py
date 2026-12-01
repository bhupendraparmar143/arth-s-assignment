"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.responses import success_response
from app.database.connection import check_database_connection
from app.modules.activity.activity_routes import router as activity_router
from app.modules.auth.auth_routes import router as auth_router
from app.modules.dashboard.dashboard_routes import router as dashboard_router
from app.modules.members.member_routes import router as member_router
from app.modules.projects.project_routes import router as project_router
from app.modules.tasks.task_routes import router as task_router
from app.modules.users.user_routes import router as user_router

configure_logging()
logger = logging.getLogger("arth.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Application startup and shutdown lifecycle hooks."""
    settings = get_settings()
    logger.info("Starting %s in %s mode", settings.APP_NAME, settings.ENVIRONMENT)
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)

    application.include_router(auth_router)
    application.include_router(user_router)
    application.include_router(project_router)
    application.include_router(member_router)
    application.include_router(task_router)
    application.include_router(dashboard_router)
    application.include_router(activity_router)

    @application.get("/api/health", tags=["System"])
    def health_check() -> JSONResponse:
        """Verify application liveness and database connectivity."""
        try:
            check_database_connection()
            db_status = "connected"
            http_status = status.HTTP_200_OK
        except Exception as exc:
            logger.warning("Health check database probe failed: %s", exc)
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "success": False,
                    "error": {
                        "code": "DATABASE_UNAVAILABLE",
                        "message": "Database connectivity check failed",
                        "details": None,
                    },
                },
            )

        return JSONResponse(
            status_code=http_status,
            content=success_response(
                data={
                    "status": "healthy",
                    "environment": settings.ENVIRONMENT,
                    "database": db_status,
                    "version": settings.APP_VERSION,
                },
                message="Service is healthy",
            ),
        )

    return application


app = create_application()
