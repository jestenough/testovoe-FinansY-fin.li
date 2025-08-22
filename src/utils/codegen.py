import secrets
import string

from typing import LiteralString

ALPHABET: LiteralString = string.ascii_letters + string.digits

def generate_code(length: int = 6) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
