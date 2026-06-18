"""비밀번호 해싱 (표준 라이브러리 PBKDF2-HMAC-SHA256 + 사용자별 salt)."""

import hashlib
import hmac
import os
import binascii

_ITERATIONS = 100_000


def hash_password(password, salt=None):
    """평문 비밀번호를 해싱해 (hash_hex, salt_hex)를 반환. salt 미지정 시 새로 생성."""
    if salt is None:
        salt = os.urandom(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return binascii.hexlify(derived).decode(), binascii.hexlify(salt).decode()


def verify_password(password, hash_hex, salt_hex):
    salt = binascii.unhexlify(salt_hex)
    calc_hex, _ = hash_password(password, salt)
    return hmac.compare_digest(calc_hex, hash_hex)
