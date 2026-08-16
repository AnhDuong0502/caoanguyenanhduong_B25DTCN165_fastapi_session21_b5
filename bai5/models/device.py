from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    device_name = Column(String(255))
    ip_address = Column(String(100))
    user_agent = Column(String(500))
    last_login = Column(DateTime)
