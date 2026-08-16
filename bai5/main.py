from fastapi import FastAPI

from database import Base, engine
from models.user import User
from models.refresh_token import RefreshToken
from models.device import Device
from models.security_log import SecurityLog
from router.auth import router as auth_router
from router.user import router as user_router
from router.security import router as security_router

app = FastAPI(title="LMS Authentication System")

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(security_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
