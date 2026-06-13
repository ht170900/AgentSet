import hashlib
import secrets

def hash_password(password: str) -> tuple[str, str]:
    """
    Hashes a password with PBKDF2-HMAC-SHA256.
    Returns:
        (password_hash, salt)
    """
    salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    ).hex()
    return pw_hash, salt

def verify_password(password: str, pw_hash: str, salt: str) -> bool:
    """
    Verifies a password against its PBKDF2-HMAC-SHA256 hash and salt.
    """
    check_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    ).hex()
    return secrets.compare_digest(check_hash, pw_hash)
