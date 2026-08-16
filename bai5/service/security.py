from datetime import datetime

from models.security_log import SecurityLog


def create_security_log(db, user_id, action, ip_address):
    log = SecurityLog(
        user_id=user_id,
        action=action,
        ip_address=ip_address,
        created_at=datetime.now(),
    )
    db.add(log)
    db.commit()
