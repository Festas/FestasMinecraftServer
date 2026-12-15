#!/usr/bin/env python3
"""Render reserved Redis ACL password hashes without enabling AI users."""

import hashlib
import os
import sys
from pathlib import Path


PASSWORDS = {
    "ai_bridge": "AI_BRIDGE_REDIS_PASSWORD",
    "ai_bot": "AI_BOT_REDIS_PASSWORD",
    "ai_status": "AI_STATUS_REDIS_PASSWORD",
}


def render_acl(template, environ):
    redis_password = environ.get("REDIS_PASSWORD", "")
    if not redis_password:
        raise ValueError("Missing REDIS_PASSWORD")
    default_line = "user default reset on __REDIS_PASSWORD_HASH__ ~* &* +@all"
    if template.count(default_line) != 1:
        raise ValueError("Expected exactly one default ACL password template")
    # Redis ACL password verifiers support only SHA-256 hashes.
    rendered = template.replace(
        default_line,
        default_line.replace(
            "__REDIS_PASSWORD_HASH__",
            f"#{hashlib.sha256(redis_password.encode('utf-8')).hexdigest()}",
        ),
    )

    values = {user: environ.get(name, "") for user, name in PASSWORDS.items()}
    if any(values.values()) and not all(values.values()):
        raise ValueError("Provide all AI Redis passwords or none")
    if any(
        len(password) != 64 or any(char not in "0123456789abcdef" for char in password)
        for password in values.values()
        if password
    ):
        raise ValueError("AI Redis passwords must be 64 lowercase hexadecimal characters")

    for user, password in values.items():
        if not password:
            continue
        line = f"user {user} off resetkeys resetchannels -@all"
        if rendered.count(line) != 1:
            raise ValueError(f"Expected exactly one disabled ACL template for {user}")
        digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
        rendered = rendered.replace(line, f"{line} #{digest}")
    return rendered


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: render_acl.py <acl-file>")
    path = Path(sys.argv[1])
    try:
        rendered = render_acl(path.read_text(), os.environ)
    except ValueError as error:
        raise SystemExit(f"::error::{error}") from None
    path.write_text(rendered)


if __name__ == "__main__":
    main()
