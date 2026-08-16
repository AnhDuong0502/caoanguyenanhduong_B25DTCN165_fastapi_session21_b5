from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class SecurityLog(Base):
    __tablename__ = "security_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=True)
    action = Column(String(100))
    ip_address = Column(String(100))
    created_at = Column(DateTime)
