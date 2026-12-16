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

    def _as(self, user, *command):
        result = self._redis(*command, user=user, secret=AI_TEST_PASSWORDS[user])
        return result.stdout + result.stderr

    def test_ai_bridge_can_run_the_rpc_protocol(self):
        stream = "festas:ai:rpc:requests"
        self.assertIn("OK", self._as("ai_bridge", "XGROUP", "CREATE", stream, "bridge", "0", "MKSTREAM"))
        self.assertRegex(self._as("ai_bot", "XADD", stream, "*", "payload", "{}"), r"\d+-\d+")
        self.assertIn(stream, self._as("ai_bridge", "XREADGROUP", "GROUP", "bridge", "c1", "COUNT", "1", "STREAMS", stream, ">"))
        self.assertIn("bridge", self._as("ai_bridge", "XINFO", "GROUPS", stream))
        self.assertNotIn("NOPERM", self._as("ai_bridge", "XAUTOCLAIM", stream, "bridge", "c1", "30000", "0-0", "COUNT", "1"))
        self.assertIn("OK", self._as("ai_bridge", "SET", "festas:ai:rpc:lock:x", "1", "NX", "PX", "10000"))
        self.assertIn("OK", self._as("ai_bridge", "SET", "festas:ai:rpc:reply:x", "{}", "EX", "60"))
        self.assertIn("OK", self._as("ai_bridge", "SET", "festas:ai:snapshot:x", "{}", "EX", "60"))
        self.assertNotIn("NOPERM", self._as("ai_bridge", "XACK", stream, "bridge", "0-1"))
        self.assertNotIn("NOPERM", self._as("ai_bridge", "XTRIM", stream, "MAXLEN", "~", "10000"))
        self.assertNotIn("NOPERM", self._as("ai_bridge", "DEL", "festas:ai:rpc:lock:x"))
        self.assertEqual(self._as("ai_bot", "GET", "festas:ai:rpc:reply:x").strip(), "{}")
        self.assertEqual(self._as("ai_bot", "GET", "festas:ai:snapshot:x").strip(), "{}")
        self.assertEqual(self._as("ai_bot", "SET", "festas:ai:public_status", "{}", "EX", "180").strip(), "OK")

    def test_ai_users_are_denied_outside_their_scope(self):
        denied = {
            "ai_bridge": (
                ("GET", "legacy:test"), ("SET", "luckperms:x", "1"),
                ("SET", "festas:ai:public_status", "{}"), ("CONFIG", "GET", "*"),
                ("FLUSHALL",), ("KEYS", "*"), ("PUBLISH", "festas:ai:rpc", "m"),
                ("XGROUP", "DESTROY", "festas:ai:rpc:requests", "bridge"),
                ("EVAL", "return 1", "0"),
            ),
            "ai_bot": (
                ("SET", "festas:ai:rpc:requests", "forged"),
                ("SET", "festas:ai:rpc:reply:x", "forged"),
                ("SET", "festas:ai:snapshot:x", "forged"),
                ("DEL", "festas:ai:rpc:requests"), ("GET", "legacy:test"),
                ("XREADGROUP", "GROUP", "bridge", "c", "STREAMS", "festas:ai:rpc:requests", ">"),
                ("CONFIG", "GET", "*"), ("SUBSCRIBE", "festas:ai:rpc"),
            ),
            "ai_status": (
                ("GET", "festas:ai:rpc:reply:x"), ("SET", "festas:ai:public_status", "{}"),
                ("GET", "legacy:test"), ("KEYS", "*"),
            ),
        }
        for user, commands in denied.items():
            for command in commands:
                with self.subTest(user=user, command=command):
                    self.assertIn("NOPERM", self._as(user, *command))

    def test_ai_status_reads_only_public_status(self):
        self._redis("SET", "festas:ai:public_status", "{}", auth=True)
        self.assertEqual(self._as("ai_status", "GET", "festas:ai:public_status").strip(), "{}")

    def test_ai_users_stay_disabled_without_secrets(self):
        rendered = render_acl(ACL_FILE.read_text(), {"REDIS_PASSWORD": TEST_PASSWORD})
        for user in PASSWORDS:
            self.assertIn(f"user {user} off resetkeys resetchannels -@all", rendered)

    def test_password_hashes_are_injected_with_least_privilege_rules(self):
        passwords = {
            env_name: AI_TEST_PASSWORDS[user]
            for user, env_name in PASSWORDS.items()
        }
        passwords["REDIS_PASSWORD"] = TEST_PASSWORD
        rendered = render_acl(ACL_FILE.read_text(), passwords)
        self.assertNotIn(TEST_PASSWORD, rendered)
        for user, env_name in PASSWORDS.items():
            self.assertIn(f"user {user} reset on #", rendered)
            self.assertNotIn(f"user {user} off", rendered)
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
