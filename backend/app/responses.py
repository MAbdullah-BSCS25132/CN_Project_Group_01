from fastapi.responses import JSONResponse


def ok(data=None, message="OK"):
    return {"success": True, "data": data, "message": message}


def error_response(code: int, message: str):
    return JSONResponse(
        status_code=code,
        content={"success": False, "error": {"code": code, "message": message}},
    )
