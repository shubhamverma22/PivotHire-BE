# app/main.py

from fastapi import FastAPI
from app.config import settings
from app.db.mongo import connect_to_mongo, close_mongo_connection
from app.middleware.cors import add_cors

# Import routers
from app.accounts.routes import router as accounts_router
from app.health import router as health_router

def create_app() -> FastAPI:
    """
    App factory pattern for testability and flexibility.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        description="PivotHire MVP Backend API",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # Enable CORS (best practice: set allowed origins in .env/settings)
    add_cors(app, settings.CORS_ORIGINS)

    # --- Register all routers here ---
    app.include_router(accounts_router, prefix=settings.API_PREFIX, tags=["Accounts"])
    app.include_router(health_router, prefix=settings.API_PREFIX, tags=["Health"])
    # You can add more routers below as your app grows:
    # app.include_router(jobs_router, prefix=settings.API_PREFIX, tags=["Jobs"])
    # app.include_router(applications_router, prefix=settings.API_PREFIX, tags=["Applications"])

    # --- Startup and shutdown events ---
    @app.on_event("startup")
    async def on_startup():
        await connect_to_mongo(app)

    @app.on_event("shutdown")
    async def on_shutdown():
        await close_mongo_connection(app)

    return app

# Expose ASGI app instance
app = create_app()
