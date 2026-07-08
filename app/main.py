"""
FastAPI application entrypoint.

Run with:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "An autonomous AI agent that plans, executes, reflects, and produces "
        "polished Word documents from natural language requests."
    ),
)

# Allow the Vite dev server (and any local frontend) to call this API directly.
# Tightening this to specific origins is recommended before a real deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

# Serve generated .docx files so the frontend can offer direct download/open links,
# e.g. GET /files/documents/business_proposal_....docx
app.mount("/files/documents", StaticFiles(directory=str(settings.DOCUMENTS_DIR)), name="documents")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return clean, structured 422 errors instead of FastAPI's default verbose format."""
    logger.warning("Request validation failed for %s: %s", request.url.path, exc.errors())
    messages = [err.get("msg", "Invalid input") for err in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={"success": False, "error": "Validation failed", "details": messages},
    )


@app.get("/")
def root() -> dict:
    """Root endpoint pointing users to the interactive docs."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "endpoints": ["/agent", "/history", "/health"],
    }
