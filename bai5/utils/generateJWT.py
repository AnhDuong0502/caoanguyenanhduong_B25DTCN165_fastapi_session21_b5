from datetime import datetime, timedelta, timezone

import jwt

SECRET_KEY = "my-super-secret-key-change-this"
ALGORITHM = "HS256"


def generate_access_token(data: dict, expires_delta: timedelta):
    payload = data.copy()
    now = datetime.now(timezone.utc)
    payload["iat"] = int(now.timestamp())
    payload["exp"] = int((now + expires_delta).timestamp())
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
