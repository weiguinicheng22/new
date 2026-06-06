"""JWT helper for decoding/inspecting tokens in tests."""
import jwt
import base64
from typing import Optional, Dict, Any


def decode_jwt(token: str, secret: str, verify: bool = True) -> Optional[Dict[str, Any]]:
    """Decode a JWT token and return the payload. Returns None if invalid."""
    try:
        if verify:
            key = base64.b64encode(secret.encode()).decode()
            return jwt.decode(token, key, algorithms=["HS256"])
        else:
            return jwt.decode(token, options={"verify_signature": False})
    except Exception:
        return None


def is_token_expiring_soon(token: str, secret: str, threshold_seconds: int = 300) -> bool:
    """Check if a JWT token is about to expire within threshold_seconds."""
    import time
    payload = decode_jwt(token, secret, verify=False)
    if payload and "exp" in payload:
        return payload["exp"] - time.time() < threshold_seconds
    return True
