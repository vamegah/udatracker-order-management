from fastapi import Request, HTTPException

async def fake_auth_middleware(request: Request):
    # placeholder auth dependency/middleware
    api_key = request.headers.get("x-api-key")
    if not api_key:
        raise HTTPException(status_code=401, detail="Unauthorized")
