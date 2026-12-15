#!/usr/bin/env python3
"""Isolated Redis ACL regression tests; run with python3 -m unittest discover -s infra/redis/tests."""

import hashlib
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ACL_FILE = ROOT / "infra/redis/users.acl"
IMAGE = "redis:7.4-alpine"
TEST_PASSWORD = "redis-acl-test-only"
AI_TEST_PASSWORDS = {
    user: hashlib.sha256(f"test-secret-for-{user}".encode()).hexdigest()
    for user in ("ai_bridge", "ai_bot", "ai_status")
}
sys.path.insert(0, str(ROOT / "infra/redis"))
from render_acl import PASSWORDS, render_acl  # noqa: E402


class RedisACLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tempdir = tempfile.TemporaryDirectory()
        acl_path = Path(cls.tempdir.name) / "users.acl"
        acl_path.write_text(
            render_acl(
                ACL_FILE.read_text(),
                {
                    "REDIS_PASSWORD": TEST_PASSWORD,
                    **{
                        name: AI_TEST_PASSWORDS[user]
                        for user, name in PASSWORDS.items()
                    },
                },
            )
        )
        cls.container = subprocess.check_output(
            [
                "docker",
                "run",
                "--detach",
                "--rm",
                "--network",
                "none",
                "--mount",
                f"type=bind,src={acl_path},dst=/tmp/users.acl,readonly",
                IMAGE,
                "redis-server",
                "--bind",
                "127.0.0.1",
                "--requirepass",
                TEST_PASSWORD,
                "--aclfile",
                "/tmp/users.acl",
            ],
            text=True,
        ).strip()
        for _ in range(50):
            result = cls._redis("PING", auth=True)
            if result.returncode == 0 and result.stdout.strip() == "PONG":
                return
            time.sleep(0.1)
        raise RuntimeError("Ephemeral Redis did not become ready")

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "container"):
            subprocess.run(
                ["docker", "stop", cls.container],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        if hasattr(cls, "tempdir"):
            cls.tempdir.cleanup()

    @classmethod
    def _redis(cls, *args, auth=False, user=None, secret=None):
        command = ["docker", "exec"]
        if auth or secret:
            command.extend(["--env", f"REDISCLI_AUTH={secret or TEST_PASSWORD}"])
        command.append(cls.container)
        command.extend(["redis-cli", "--no-auth-warning", "--raw"])
        if user:
            command.extend(["--user", user])
        command.extend(args)
        return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_legacy_default_user_and_healthcheck_ping_still_work(self):
        self.assertIn("NOAUTH", self._redis("PING").stdout)
        self.assertEqual(self._redis("PING", auth=True).stdout.strip(), "PONG")
        self.assertEqual(
            self._redis("SET", "legacy:test", "ok", auth=True).stdout.strip(),
            "OK",
        )
        self.assertEqual(
            self._redis("GET", "legacy:test", auth=True).stdout.strip(),
            "ok",
        )
        self.assertEqual(
            self._redis("PUBLISH", "legacy:messaging:test", "update", auth=True)
            .stdout.strip(),
            "0",
        )

    def test_reserved_ai_users_cannot_use_rpc_keys_admin_or_pubsub(self):
        for user in ("ai_bridge", "ai_bot", "ai_status"):
            for command in (
                ("SET", "festas:ai:request:test", "request"),
                ("GET", "unrelated:key"),
                ("CONFIG", "GET", "*"),
                ("PUBLISH", "festas:ai:rpc", "message"),
                ("SUBSCRIBE", "festas:ai:rpc"),
            ):
                with self.subTest(user=user, command=command):
                    result = self._redis(
                        *command,
                        user=user,
                        secret=AI_TEST_PASSWORDS[user],
                    )
                    self.assertIn("WRONGPASS", result.stdout + result.stderr)

    def test_password_hashes_are_injected_without_enabling_users(self):
        passwords = {
            env_name: AI_TEST_PASSWORDS[user]
            for user, env_name in PASSWORDS.items()
        }
        passwords["REDIS_PASSWORD"] = TEST_PASSWORD
        rendered = render_acl(ACL_FILE.read_text(), passwords)
        self.assertNotIn(TEST_PASSWORD, rendered)
        for user, env_name in PASSWORDS.items():
            self.assertIn(f"user {user} off resetkeys resetchannels -@all #", rendered)
            self.assertNotIn(passwords[env_name], rendered)
        with self.assertRaisesRegex(ValueError, "all AI Redis passwords"):
            render_acl(
                ACL_FILE.read_text(),
                {
                    "REDIS_PASSWORD": TEST_PASSWORD,
                    next(iter(PASSWORDS.values())): "partial",
                },
            )
        with self.assertRaisesRegex(ValueError, "64 lowercase hexadecimal"):
            render_acl(
                ACL_FILE.read_text(),
                {
                    "REDIS_PASSWORD": TEST_PASSWORD,
                    **{name: "too-short" for name in PASSWORDS.values()},
                },
            )


if __name__ == "__main__":
    unittest.main()
