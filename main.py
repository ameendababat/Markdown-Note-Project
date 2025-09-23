from fastapi import FastAPI
from src.routes import auth, notes, folders, grammar
from src.config.settings import API_PREFIX
from src.common.db.connection import engine
from src.models import base
from src.middleware.auth import AuthMiddleware
import uvicorn


base.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Markdown Notes API",
    description="A backend service for creating, managing, and sharing Markdown notes",
    docs_url=f"{API_PREFIX}/docs",
)

app.add_middleware(
    AuthMiddleware,
    exclude_paths=[
        f"{API_PREFIX}/auth/login",  
        f"{API_PREFIX}/auth/register"
    ]
    )



app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(notes.router, prefix=API_PREFIX)
app.include_router(folders.router, prefix=API_PREFIX)
app.include_router(grammar.router, prefix=API_PREFIX)

@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint to check if the API is running.
    """
    return {"message": "Markdown Notes API"}




if __name__ == "__main__":
    uvicorn.run(app, port=9000, host="0.0.0.0", reload=True)