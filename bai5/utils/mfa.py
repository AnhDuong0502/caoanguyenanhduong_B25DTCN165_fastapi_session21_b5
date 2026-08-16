import pyotp


def generate_mfa_secret():
    return pyotp.random_base32()


def verify_mfa(secret: str, otp: str):
    totp = pyotp.TOTP(secret)
    return totp.verify(otp)
