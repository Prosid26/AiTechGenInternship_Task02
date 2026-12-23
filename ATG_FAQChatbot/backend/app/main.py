"""
FastAPI Application Entry Point.

Main application with all routes, middleware, and configuration.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path

from app.core.config import settings
from app.core.database import init_db, close_db
from app.api.v1 import (
    auth,
    organizations,
    chatbots,
    faqs,
    ingestion,
    chat,
    widget,
    health,
    api_keys,
    webhooks,
    analytics,
    feedback,
    handoffs,
    users,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title="CiteFAQ API",
    description="AI-powered FAQ chatbot with citation support",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["health"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(organizations.router, prefix="/api/v1", tags=["organizations"])
app.include_router(chatbots.router, prefix="/api/v1", tags=["chatbots"])
app.include_router(faqs.router, prefix="/api/v1", tags=["faqs"])
app.include_router(ingestion.router, prefix="/api/v1", tags=["ingestion"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(widget.router, prefix="/api/v1", tags=["widget"])
app.include_router(api_keys.router, prefix="/api/v1", tags=["api-keys"])
app.include_router(webhooks.router, prefix="/api/v1", tags=["webhooks"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])
app.include_router(feedback.router, prefix="/api/v1", tags=["feedback"])
app.include_router(handoffs.router, prefix="/api/v1", tags=["handoffs"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])


# Widget JavaScript serving
@app.get("/widget/citefaq-widget.js", include_in_schema=False)
async def serve_widget_js():
    """Serve the widget JavaScript file."""
    # Try widget build first
    widget_path = Path(__file__).resolve().parents[2] / "widget" / "dist" / "citefaq-widget.js"
    if widget_path.exists():
        return FileResponse(
            widget_path,
            media_type="application/javascript",
            headers={
                "Cache-Control": "public, max-age=3600",
                "Access-Control-Allow-Origin": "*",
            },
        )

    # Fallback to frontend build
    frontend_widget_path = (
        Path(__file__).resolve().parents[2] / "frontend" / "dist" / "widget" / "citefaq-widget.js"
    )
    if frontend_widget_path.exists():
        return FileResponse(
            frontend_widget_path,
            media_type="application/javascript",
            headers={
                "Cache-Control": "public, max-age=3600",
                "Access-Control-Allow-Origin": "*",
            },
        )

    # Return minimal fallback
    from fastapi.responses import Response
    return Response(
        content="""
(function() {
    console.warn('CiteFAQ widget not built. Run `npm run build` in widget directory.');
    window.CiteFAQ = window.CiteFAQ || {};
    window.CiteFAQ.init = function() {
        console.error('Widget not available');
    };
})();
""",
        media_type="application/javascript",
        headers={"Access-Control-Allow-Origin": "*"},
    )


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API info."""
    return {
        "name": "CiteFAQ API",
        "version": "1.0.0",
        "description": "AI-powered FAQ chatbot with citation support",
        "docs": "/docs",
        "health": "/health",
        "widget": "/widget/citefaq-widget.js",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
    )