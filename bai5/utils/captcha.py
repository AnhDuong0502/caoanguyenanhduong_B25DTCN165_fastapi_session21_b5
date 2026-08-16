def require_captcha(failed_attempts: int, captcha_valid: bool):
    if failed_attempts >= 3:
        if not captcha_valid:
            return False
    return True
