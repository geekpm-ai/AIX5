"""Single-process SQLite storage with serialized access from background workers."""

import hashlib
import json
import logging
import os
import secrets
import sqlite3
import tempfile
import threading
import time
import uuid
from functools import wraps
from pathlib import Path

from argon2 import PasswordHasher
from cryptography.fernet import Fernet, InvalidToken

from .config import DB_PATH, DEFAULT_SETTINGS
from .schemas import CameraConfig

log = logging.getLogger("aix5.store")
CAMERA_FIELDS = set(CameraConfig.model_fields) | {"id", "source_type", "created_at"}


def synchronized(method):
    @wraps(method)
    def call(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)

    return call


class Store:
    def __init__(self, path=DB_PATH):
        self._lock = threading.RLock()
        self.root = Path(path).parent
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; PRAGMA foreign_keys=ON;
        PRAGMA busy_timeout=5000;
        CREATE TABLE IF NOT EXISTS kv(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY,config TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rules(id TEXT PRIMARY KEY,camera_id TEXT NOT NULL,
          config TEXT NOT NULL,FOREIGN KEY(camera_id) REFERENCES sources(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS detections(id TEXT PRIMARY KEY,camera_id TEXT NOT NULL,
          created REAL NOT NULL,payload TEXT NOT NULL,image_path TEXT NOT NULL,size INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS detection_time ON detections(created);
        CREATE INDEX IF NOT EXISTS detection_page ON detections(created DESC,id DESC);
        CREATE INDEX IF NOT EXISTS detection_camera ON detections(camera_id,created);
        CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS onvif_nonces(nonce_hash TEXT PRIMARY KEY,expires REAL NOT NULL);
        """)
        if not self.get("device_id"):
            self.set("device_id", uuid.uuid4().hex)
            self.set("settings", DEFAULT_SETTINGS)
            self.set("ha_token", secrets.token_urlsafe(32))
        settings = self.get("settings", {})
        # Keep only settings understood by the current application.
        cleaned_settings = {key: value for key, value in settings.items() if key in DEFAULT_SETTINGS}
        if cleaned_settings != settings:
            settings = cleaned_settings
            self.set("settings", settings)
        if (
            "preview_resolution" not in settings
            or "allow_software_fallback" not in settings
            or "timezone" not in settings
            or "remote_access" not in settings
            or "large_model" not in settings
        ):
            self.set("settings", {**DEFAULT_SETTINGS, **settings})
        # Preserve all existing credentials, including older installations.
        if not self.get("password_hash"):
            password = secrets.token_urlsafe(18)
            self.set("username", "admin")
            self.set("password_hash", PasswordHasher().hash(password))
            self.set_onvif_password(password)
            credentials = Path(path).parent / "initial-admin.txt"
            credentials.write_text(
                f"用户名：admin\n密码：{password}\n首次登录后请修改密码。\n"
            )
            credentials.chmod(0o600)
        self.set("credential_version", 3)
        Path(path).chmod(0o600)

    @synchronized
    def close(self):
        self.db.close()

    @synchronized
    def get(self, key, default=None):
        row = self.db.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(row["value"]) if row else default

    @synchronized
    def set(self, key, value):
        with self.db:
            self.db.execute(
                "INSERT INTO kv VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, json.dumps(value, ensure_ascii=False)),
            )

    @synchronized
    def cameras(self):
        cameras = [
            {k: v for k, v in json.loads(r["config"]).items() if k in CAMERA_FIELDS}
            for r in self.db.execute("SELECT config FROM sources ORDER BY rowid")
        ]
        order = {cid: index for index, cid in enumerate(self.get("camera_order", []))}
        # Unsorted/new cameras retain their insertion order at the end.
        return sorted(cameras, key=lambda camera: order.get(camera["id"], len(order)))

    @synchronized
    def reorder_cameras(self, camera_ids):
        existing = {row["id"] for row in self.db.execute("SELECT id FROM sources")}
        if len(camera_ids) != len(existing) or set(camera_ids) != existing:
            raise ValueError("设备列表已变化，请刷新后重新排序")
        self.set("camera_order", camera_ids)

    @synchronized
    def camera(self, cid):
        return next((c for c in self.cameras() if c["id"] == cid), None)

    @synchronized
    def save_camera(self, camera):
        config = {k: v for k, v in camera.items() if k in CAMERA_FIELDS}
        with self.db:
            self.db.execute(
                "INSERT INTO sources VALUES (?,?) ON CONFLICT(id) DO UPDATE SET config=excluded.config",
                (camera["id"], json.dumps(config, ensure_ascii=False)),
            )

    @synchronized
    def delete_camera(self, cid):
        with self.db:
            self.db.execute("DELETE FROM sources WHERE id=?", (cid,))
            order = self.get("camera_order", [])
            if cid in order:
                self.db.execute(
                    "UPDATE kv SET value=? WHERE key='camera_order'",
                    (json.dumps([item for item in order if item != cid]),),
                )

    @synchronized
    def rules(self, cid=None, *, newest_first=False):
        rows = self.db.execute(
            "SELECT config FROM rules" + (" WHERE camera_id=?" if cid else "")
            + (" ORDER BY rowid DESC" if newest_first else " ORDER BY rowid"),
            (cid,) if cid else (),
        )
        return [json.loads(r["config"]) for r in rows]

    @synchronized
    def save_rule(self, rule):
        with self.db:
            self.db.execute(
                "INSERT INTO rules VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET config=excluded.config",
                (rule["id"], rule["camera_id"], json.dumps(rule, ensure_ascii=False)),
            )

    @synchronized
    def delete_rule(self, rid):
        with self.db:
            self.db.execute("DELETE FROM rules WHERE id=?", (rid,))

    @synchronized
    def create_session(self):
        token = secrets.token_urlsafe(32)
        with self.db:
            self.db.execute("DELETE FROM sessions WHERE expires<?", (time.time(),))
            self.db.execute(
                "INSERT INTO sessions VALUES (?,?)",
                (hashlib.sha256(token.encode()).hexdigest(), time.time() + 43200),
            )
        return token

    @synchronized
    def valid_session(self, token):
        return bool(
            token
            and self.db.execute(
                "SELECT 1 FROM sessions WHERE token_hash=? AND expires>?",
                (hashlib.sha256(token.encode()).hexdigest(), time.time()),
            ).fetchone()
        )

    @synchronized
    def logout(self, token):
        with self.db:
            self.db.execute(
                "DELETE FROM sessions WHERE token_hash=?",
                (hashlib.sha256(token.encode()).hexdigest(),),
            )

    @synchronized
    def change_password(self, password_hash, password=None):
        self.change_account(self.get("username"), password_hash, password)

    @synchronized
    def change_account(self, username, password_hash=None, password=None):
        # Prepare encryption before updating the account so a filesystem error
        # cannot leave its Argon2 hash and ONVIF secret on different passwords.
        encrypted = (
            self._encrypt_onvif_password(
                username, password_hash or self.get("password_hash"), password
            )
            if password is not None
            else None
        )
        with self.db:
            self.db.execute(
                "UPDATE kv SET value=? WHERE key='username'", (json.dumps(username),)
            )
            if password_hash is not None:
                self.db.execute(
                    "UPDATE kv SET value=? WHERE key='password_hash'",
                    (json.dumps(password_hash),),
                )
            self.db.execute("DELETE FROM sessions")
            self.db.execute("DELETE FROM kv WHERE key='onvif_credential'")
            if encrypted is not None:
                self.db.execute(
                    "INSERT INTO kv VALUES ('onvif_credential', ?)",
                    (json.dumps(encrypted),),
                )
        try:
            (self.root / "initial-admin.txt").unlink(missing_ok=True)
        except OSError:
            log.exception("初始账号文件清理失败")

    def _onvif_cipher(self, *, create=False):
        """Keep the encryption key outside SQLite and restrict it to its owner."""
        path = self.root / ".onvif-secret.key"
        try:
            path.chmod(0o600)
            return Fernet(path.read_bytes())
        except (FileNotFoundError, ValueError):
            if not create:
                raise
        # Only a verified password write may recover a missing/malformed key.
        # Publish a complete file atomically: power loss during the write must
        # not leave an empty key that prevents subsequent valid web logins.
        key = Fernet.generate_key()
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=self.root, prefix=".onvif-key-", delete=False
            ) as stream:
                temporary = Path(stream.name)
                stream.write(key)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return Fernet(key)

    def _encrypt_onvif_password(self, username, password_hash, password):
        payload = json.dumps(
            {
                "username": username,
                "password_hash": password_hash,
                "password": password,
            },
            ensure_ascii=False,
        ).encode("utf-8")
        return self._onvif_cipher(create=True).encrypt(payload).decode("ascii")

    @synchronized
    def set_onvif_password(self, password):
        """Persist a password already verified against the current account."""
        if self.onvif_password() == password:
            return
        self.set(
            "onvif_credential",
            self._encrypt_onvif_password(
                self.get("username"), self.get("password_hash"), password
            ),
        )

    @synchronized
    def set_ddns_credential(self, credential):
        if credential is None:
            with self.db:
                self.db.execute("DELETE FROM kv WHERE key='ddns_credential'")
            return
        payload = json.dumps(credential, ensure_ascii=False) if isinstance(credential, dict) else json.dumps({"legacy": credential})
        encrypted = self._onvif_cipher(create=True).encrypt(payload.encode("utf-8")).decode("ascii")
        self.set("ddns_credential", encrypted)

    @synchronized
    def ddns_credential(self):
        encrypted = self.get("ddns_credential")
        if not encrypted:
            return None
        try:
            payload = self._onvif_cipher().decrypt(encrypted.encode("ascii")).decode("utf-8")
            parsed = json.loads(payload)
            return parsed.get("legacy") if isinstance(parsed, dict) and "legacy" in parsed else parsed
        except (OSError, InvalidToken, ValueError, UnicodeDecodeError):
            return None

    @synchronized
    def onvif_password(self):
        encrypted = self.get("onvif_credential")
        if not encrypted:
            return None
        try:
            payload = json.loads(
                self._onvif_cipher().decrypt(encrypted.encode("ascii"))
            )
        except (OSError, InvalidToken, ValueError, TypeError):
            # Fail closed if a backup was restored without its local key.
            return None
        if payload.get("username") != self.get("username") or payload.get(
            "password_hash"
        ) != self.get("password_hash"):
            return None
        return payload.get("password")

    @synchronized
    def consume_onvif_nonce(self, nonce_hash, expires, now):
        with self.db:
            self.db.execute("DELETE FROM onvif_nonces WHERE expires<?", (now,))
            try:
                self.db.execute(
                    "INSERT INTO onvif_nonces VALUES (?,?)", (nonce_hash, expires)
                )
            except sqlite3.IntegrityError:
                return False
        return True

    @synchronized
    def insert_event(self, event, image=None):
        # A switch-off can race screenshot persistence in a background
        # thread. Mark that late queued event paused inside the same lock
        # used to save settings, so it cannot remain "generating" forever.
        if (event.get("ai_status") == "pending"
                and not self.get("settings", {}).get("large_model", {}).get("enabled", True)):
            event["ai_status"] = "paused"
        path = Path(event["image_path"])
        temp_path = None
        published = False
        if image is not None and path.exists():
            raise FileExistsError(path)
        try:
            if image is not None:
                with tempfile.NamedTemporaryFile(
                    dir=path.parent, prefix=".event-", delete=False
                ) as f:
                    temp_path = Path(f.name)
                    f.write(image)
                    f.flush()
                    os.fsync(f.fileno())
                temp_path.replace(path)
                published = True
                event["size"] = len(image)
            with self.db:
                self.db.execute(
                    "INSERT INTO detections VALUES (?,?,?,?,?,?)",
                    (
                        event["id"],
                        event["camera_id"],
                        event["created"],
                        json.dumps(event, ensure_ascii=False),
                        str(path),
                        event["size"],
                    ),
                )
        except BaseException:
            if published:
                path.unlink(missing_ok=True)
            raise
        finally:
            if temp_path:
                temp_path.unlink(missing_ok=True)

    @staticmethod
    def _event_filter(cid=None, event_type=None, target_type=None, start=None, end=None):
        clauses, args = [], []
        for column, value in [
            ("camera_id", cid),
            ("json_extract(payload,'$.event_type')", event_type),
            ("json_extract(payload,'$.target_type')", target_type),
        ]:
            if value:
                clauses.append(column + "=?")
                args.append(value)
        if start is not None:
            clauses.append("created>=?")
            args.append(start)
        if end is not None:
            clauses.append("created<?")
            args.append(end)
        return clauses, args

    @synchronized
    def events(self, cid=None, limit=100, event_type=None, target_type=None,
               start=None, end=None):
        return self.event_batch(cid, event_type, target_type, start, end, limit=limit)

    @synchronized
    def event_batch(self, cid=None, event_type=None, target_type=None, start=None,
                    end=None, cursor=None, limit=60, offset=0):
        """Fetch one bounded batch, with a stable tie-breaker for equal timestamps."""
        clauses, args = self._event_filter(cid, event_type, target_type, start, end)
        if cursor is not None:
            clauses.append("(created,id)<(?,?)")
            args.extend(cursor)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        rows = self.db.execute(
            "SELECT id,created,payload FROM detections" + where
            + " ORDER BY created DESC,id DESC LIMIT ? OFFSET ?",
            [*args, int(limit), max(0, int(offset))],
        ).fetchall()
        # The indexed columns are authoritative even for legacy payloads.
        return [{**json.loads(row["payload"]), "id": row["id"], "created": row["created"]}
                for row in rows]

    @synchronized
    def event_page(self, cid=None, event_type=None, target_type=None, start=None,
                   end=None, cursor=None, limit=60, offset=0):
        clauses, args = self._event_filter(cid, event_type, target_type, start, end)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        total = self.db.execute("SELECT COUNT(*) FROM detections" + where, args).fetchone()[0]
        rows = self.event_batch(cid, event_type, target_type, start, end, cursor,
                                limit + 1, offset)
        return {"items": rows[:limit], "total": total, "has_more": len(rows) > limit}

    @synchronized
    def event_timeline(self, start, end, cid=None, event_type=None, target_type=None,
                       bucket_seconds=300):
        """Count the entire day, independent of the list's page size."""
        clauses, args = self._event_filter(cid, event_type, target_type, start, end)
        rows = self.db.execute(
            "SELECT CAST((created-?)/? AS INTEGER) AS bucket,COUNT(*) AS count "
            "FROM detections WHERE " + " AND ".join(clauses) + " GROUP BY bucket",
            [start, bucket_seconds, *args],
        ).fetchall()
        return {row["bucket"]: row["count"] for row in rows}

    @synchronized
    def event_summary(self):
        row = self.db.execute(
            "SELECT COUNT(*) AS total,MIN(created) AS oldest,MAX(created) AS newest,"
            "COALESCE(SUM(size),0) AS event_bytes FROM detections"
        ).fetchone()
        return dict(row)

    @synchronized
    def event(self, eid):
        row = self.db.execute(
            "SELECT payload FROM detections WHERE id=?", (eid,)
        ).fetchone()
        return json.loads(row["payload"]) if row else None

    @synchronized
    def update_event_ai_title(self, eid, title, status="done", error=None,
                              duration_ms=None, retry_at=None):
        """Update the asynchronous InternVL3 title without replacing the image."""

        row = self.db.execute(
            "SELECT payload FROM detections WHERE id=?", (eid,)
        ).fetchone()
        if row is None:
            return False
        payload = json.loads(row["payload"])
        if title is not None:
            payload["ai_title"] = title
        payload["ai_status"] = status
        payload["ai_updated_at"] = time.time()
        payload["ai_retry_at"] = retry_at
        if duration_ms is not None:
            payload["ai_duration_ms"] = duration_ms
        if status == "done":
            payload["ai_model"] = "InternVL3-1B"
        if error:
            payload["ai_error"] = str(error)[:240]
        else:
            payload.pop("ai_error", None)
        with self.db:
            self.db.execute(
                "UPDATE detections SET payload=? WHERE id=?",
                (json.dumps(payload, ensure_ascii=False), eid),
            )
        return True

    @synchronized
    def recover_event_ai_jobs(self):
        with self.db:
            self.db.execute(
                "UPDATE detections SET payload=json_set(payload,'$.ai_status','pending') "
                "WHERE json_extract(payload,'$.ai_status') IN ('processing','paused')"
            )

    @synchronized
    def pause_event_ai_jobs(self):
        with self.db:
            self.db.execute(
                "UPDATE detections SET payload=json_set(payload,'$.ai_status','paused') "
                "WHERE json_extract(payload,'$.ai_status') IN ('processing','pending')"
            )

    @synchronized
    def event_ai_titles(self, ids):
        if not ids:
            return []
        rows = self.db.execute(
            "SELECT id,payload FROM detections WHERE id IN (" + ','.join('?' for _ in ids) + ")",
            ids,
        ).fetchall()
        return [{"id": row["id"], **{key: json.loads(row["payload"]).get(key)
                                    for key in ("ai_title", "ai_status", "ai_duration_ms")}}
                for row in rows]

    @synchronized
    def claim_event_ai_job(self, min_interval_seconds=0, now=None):
        """Read only queued records, never backfill unrelated historical events."""
        now = time.time() if now is None else now
        with self.db:
            last_started = self.get("vlm_last_started_at", 0)
            if last_started and now < last_started + min_interval_seconds:
                return None
            row = self.db.execute(
                "SELECT payload FROM detections WHERE json_extract(payload,'$.ai_status')='pending' "
                "AND COALESCE(json_extract(payload,'$.ai_retry_at'),0)<=? "
                "ORDER BY created,id LIMIT 1", (now,)
            ).fetchone()
            if row is None:
                return None
            event = json.loads(row['payload'])
            event['ai_status'] = 'processing'
            event['ai_started_at'] = now
            event['ai_attempts'] = event.get('ai_attempts', 0) + 1
            self.db.execute("UPDATE detections SET payload=? WHERE id=?",
                            (json.dumps(event, ensure_ascii=False), event['id']))
            self.db.execute(
                "INSERT INTO kv(key,value) VALUES ('vlm_last_started_at',?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (json.dumps(now),)
            )
            return event

    @synchronized
    def purge(self, days, max_bytes):
        cutoff = time.time() - days * 86400
        with self.db:
            rows = self.db.execute(
                "SELECT id,image_path,size FROM detections WHERE created<? ORDER BY created",
                (cutoff,),
            ).fetchall()
            for row in rows:
                self._delete_event(row)
            total = self.db.execute(
                "SELECT COALESCE(SUM(size),0) AS n FROM detections"
            ).fetchone()["n"]
            if total > max_bytes:
                rows = self.db.execute(
                    "SELECT id,image_path,size FROM detections ORDER BY created"
                ).fetchall()
                for row in rows:
                    if total <= int(max_bytes * 0.9):
                        break
                    if self._delete_event(row):
                        total -= row["size"]

    def _delete_event(self, row):
        try:
            Path(row["image_path"]).unlink(missing_ok=True)
        except OSError:
            log.exception("事件截图清理失败 id=%s", row["id"])
            return False
        self.db.execute("DELETE FROM detections WHERE id=?", (row["id"],))
        return True

    def _storage_snapshot(self):
        """Return storage accounting and candidates safe for cleanup."""
        data_root = self.root.resolve()
        events_root = (self.root / "events").resolve()
        referenced = set()
        for row in self.db.execute("SELECT payload FROM detections"):
            try:
                path = Path(json.loads(row["payload"]).get("image_path", "")).resolve()
                if path.is_relative_to(events_root):
                    referenced.add(path)
            except (OSError, TypeError, ValueError):
                continue
        data_bytes = events_bytes = events_files = 0
        candidates = {}
        image_suffixes = {".jpg", ".jpeg", ".png", ".webp"}
        temporary_prefixes = (".event-", ".tmp-")
        temporary_suffixes = {".tmp", ".part", ".next"}
        for path in data_root.rglob("*"):
            if not path.is_file() or path.is_symlink():
                continue
            try:
                size = path.stat().st_size
                data_bytes += size
                in_events = path.is_relative_to(events_root)
                if in_events:
                    events_files += 1
                    events_bytes += size
                    if path.resolve() not in referenced and path.suffix.lower() in image_suffixes:
                        candidates[str(path)] = (path, size, "orphan_event_image")
                if path.name.startswith(temporary_prefixes) or path.suffix in temporary_suffixes:
                    candidates[str(path)] = (path, size, "temporary_file")
            except OSError:
                continue
        values = list(candidates.values())
        return {
            "data_dir": str(data_root),
            "events_dir": str(events_root),
            "data_bytes": data_bytes,
            "events_bytes": events_bytes,
            "events_files": events_files,
            "event_records": self.db.execute("SELECT COUNT(*) FROM detections").fetchone()[0],
            "garbage_files": len(values),
            "garbage_bytes": sum(item[1] for item in values),
            "garbage": [
                {"path": str(item[0].relative_to(data_root)), "bytes": item[1], "kind": item[2]}
                for item in values
            ],
        }

    @synchronized
    def storage_status(self):
        return self._storage_snapshot()

    @synchronized
    def cleanup_storage(self):
        snapshot = self._storage_snapshot()
        deleted = []
        for item in snapshot["garbage"]:
            path = (self.root / item["path"]).resolve()
            try:
                if path.is_file() and not path.is_symlink() and path.is_relative_to(self.root.resolve()):
                    path.unlink()
                    deleted.append(item)
            except OSError:
                continue
        return {
            "deleted_files": len(deleted),
            "deleted_bytes": sum(item["bytes"] for item in deleted),
            "items": deleted,
        }
