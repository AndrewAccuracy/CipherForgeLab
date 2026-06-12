from app.constants import CODE_SUCCESS


def success_response(algorithm: str, data: dict):
    return {
        "code": CODE_SUCCESS,
        "message": "success",
        "algorithm": algorithm,
        "data": data,
    }


def error_response(code: int, message: str, algorithm: str = "unknown"):
    return {
        "code": code,
        "message": message,
        "algorithm": algorithm,
        "data": None,
    }
