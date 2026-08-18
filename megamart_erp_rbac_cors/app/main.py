from fastapi import FastAPI

from starlette.middleware.cors import CORSMiddleware

from app.middleware import (
    RBACMiddleware,
    RequestLoggingMiddleware,
)


app = FastAPI(
    title="MegaMart ERP - RBAC & CORS",
    description="Bài thực hành Middleware phân quyền và CORS bảo mật.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://internal.megamart.com",
    ],
    allow_methods=[
        "GET",
        "POST",
    ],
    allow_headers=[
        "Content-Type",
        "X-User-Role",
    ],
    allow_credentials=False,
)

app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RBACMiddleware)


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "ok",
        "message": "MegaMart ERP API is running",
    }



@app.get("/api/v1/salary/modify", tags=["ERP"])
def salary_modify():
    return {
        "status": 200,
        "message": "Salary API accessed successfully",
        "data": "Only ADMIN and HR can access this API",
    }


@app.get("/api/v1/system/settings", tags=["ERP"])
def system_settings():
    return {
        "status": 200,
        "message": "System settings accessed successfully",
        "data": "Only ADMIN can access this API",
    }


@app.get("/api/v1/profile", tags=["ERP"])
def profile():
    return {
        "status": 200,
        "message": "Profile accessed successfully",
        "data": "ADMIN / HR / STAFF can access this API",
    }


@app.get("/api/v1/public-info", tags=["ERP"])
def public_info():
    return {
        "status": 200,
        "message": "This is a public API",
    }
