import os
import base64
import jwt
from fastapi import Header, HTTPException, status

JWT_SECRET_B64 = os.getenv("JWT_SECRET_B64")
SECRET_BYTES = base64.b64decode(JWT_SECRET_B64)


def get_current_student_email(authorization: str = Header(None)) -> str:

    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or malformed Authorization header"
        )

    token = authorization[len("Bearer "):]

    try:
        payload = jwt.decode(token, SECRET_BYTES, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    email = payload.get("sub")
    if email is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token missing subject")

    return email