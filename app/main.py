from fastapi import FastAPI

from app.core.config import settings

from app.core.exceptions import (AppException, 
                                 app_exception_handler,
                                 global_exception_handler)

from app.api.auth import router as auth_router
from app.api.query import router as query_router
from app.api.history import router as history_router


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

@app.get("/health")
def health():
    return {"status": "healthy"}

app.include_router(auth_router)
app.include_router(query_router)
app.include_router(history_router)

