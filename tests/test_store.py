import time
from pathlib import Path

import pytest
from argon2 import PasswordHasher

from aix5_ai.store import Store


@pytest.fixture
def store(tmp_path):
    instance = Store(tmp_path / "app.db")
    yield instance
    instance.close()


def test_existing_password_survives_upgrade_and_restart(tmp_path):
    path = tmp_path / "app.db"
    store = Store(path)
    password_hash = PasswordHasher().hash("existing-password")
    store.set("password_hash", password_hash)
    store.set("username", "existing-user")
    store.set("credential_version", 1)
    store.close()
    store = Store(path)
    assert store.get("username") == "existing-user"
    assert store.get("password_hash") == password_hash
    store.close()


def test_camera_persistence_excludes_all_runtime_state(store):
    store.save_camera(
        {
            "id": "c",
            "name": "camera",
            "rtsp_url": "rtsp://localhost/test",
            "last_frame": b"jpeg",
            "detection_payload": {"detections": []},
            "software_cooldown_until": 123,
            "force_software": True,
        }
    )
    assert store.camera("c") == {
        "id": "c",
        "name": "camera",
        "rtsp_url": "rtsp://localhost/test",
    }


def test_password_change_invalidates_all_sessions_and_removes_initial_file(
    store, tmp_path
):
    token = store.create_session()
    assert store.valid_session(token)
    assert (tmp_path / "initial-admin.txt").exists()
    store.change_password(PasswordHasher().hash("new-password"))
    assert not store.valid_session(token)
    assert not (tmp_path / "initial-admin.txt").exists()


def test_ddns_credential_is_encrypted_and_survives_restart(store, tmp_path):
    store.set_ddns_credential("cloudflare-secret")
    assert store.ddns_credential() == "cloudflare-secret"
    assert "cloudflare-secret" not in (tmp_path / "app.db").read_bytes().decode("utf-8", "ignore")
    store.close()
    reopened = Store(tmp_path / "app.db")
    try:
        assert reopened.ddns_credential() == "cloudflare-secret"
    finally:
        reopened.close()


def event(tmp_path, eid, target="person", created=None):
    return {
        "id": eid,
        "camera_id": "c",
        "created": created or time.time(),
        "event_type": "target_detected",
        "target_type": target,
        "image_path": str(tmp_path / f"{eid}.jpg"),
        "size": 4,
    }


def test_event_filters_apply_before_limit(store, tmp_path):
    store.insert_event(event(tmp_path, "old-person", created=time.time() - 1), b"jpeg")
    store.insert_event(event(tmp_path, "new-cat", target="cat"), b"jpeg")
    assert [e["id"] for e in store.events(limit=1, target_type="person")] == [
        "old-person"
    ]


def test_event_write_is_atomic_and_rollback_cleans_image(store, tmp_path):
    entry = event(tmp_path, "e")
    store.insert_event(entry, b"jpeg")
    assert Path(entry["image_path"]).read_bytes() == b"jpeg"
    bad = event(tmp_path, "bad")
    bad["not_json"] = object()
    with pytest.raises(TypeError):
        store.insert_event(bad, b"jpeg")
    assert not Path(bad["image_path"]).exists()
    assert not list(tmp_path.glob(".event-*"))
    assert store.event("bad") is None


def test_async_event_title_update_preserves_screenshot_and_payload(store, tmp_path):
    entry = event(tmp_path, "ai-title")
    store.insert_event(entry, b"original")
    assert store.update_event_ai_title("ai-title", "客厅有人活动", "done")
    saved = store.event("ai-title")
    assert saved["ai_title"] == "客厅有人活动"
    assert saved["ai_status"] == "done"
    assert Path(saved["image_path"]).read_bytes() == b"original"


def test_retention_cleans_oldest_images_to_low_watermark(store, tmp_path):
    for i in range(3):
        store.insert_event(event(tmp_path, str(i), created=time.time() - i), b"jpeg")
    store.purge(7, 9)
    remaining = store.events()
    assert len(remaining) == 2
    assert {e["id"] for e in remaining} == {"0", "1"}
    assert not (tmp_path / "2.jpg").exists()


def test_duplicate_event_never_deletes_original_image(store, tmp_path):
    entry = event(tmp_path, "e")
    store.insert_event(entry, b"original")
    with pytest.raises(FileExistsError):
        store.insert_event(entry, b"replacement")
    assert Path(entry["image_path"]).read_bytes() == b"original"
    assert store.event("e") is not None


def test_camera_order_persists_and_new_devices_append(tmp_path):
    path = tmp_path / "order.db"
    store = Store(path)
    for cid in ["a", "b", "c"]:
        store.save_camera({"id": cid, "name": cid, "rtsp_url": "rtsp://localhost"})
    store.reorder_cameras(["c", "a", "b"])
    store.close()
    store = Store(path)
    try:
        assert [c["id"] for c in store.cameras()] == ["c", "a", "b"]
        store.delete_camera("a")
        store.save_camera({"id": "d", "name": "d", "rtsp_url": "rtsp://localhost"})
        assert [c["id"] for c in store.cameras()] == ["c", "b", "d"]
        assert store.get("camera_order") == ["c", "b"]
    finally:
        store.close()


def test_invalid_camera_order_cannot_change_saved_order(store):
    for cid in ["a", "b"]:
        store.save_camera({"id": cid, "name": cid})
    store.reorder_cameras(["b", "a"])
    for order in [["a"], ["a", "a"], ["a", "unknown"]]:
        with pytest.raises(ValueError):
            store.reorder_cameras(order)
    assert [c["id"] for c in store.cameras()] == ["b", "a"]


def test_legacy_settings_get_resolution_default_without_losing_configuration(tmp_path):
    path = tmp_path / "legacy.db"
    store = Store(path)
    settings = store.get("settings")
    settings.pop("preview_resolution")
    settings["retention_days"] = 30
    settings["max_event_storage_mb"] = 4096
    store.set("settings", settings)
    store.close()
    store = Store(path)
    try:
        actual = store.get("settings")
        assert actual["preview_resolution"] == "960x540"
        assert actual["retention_days"] == 30
        assert actual["max_event_storage_mb"] == 4096
    finally:
        store.close()


def test_retention_days_apply_to_event_records_and_images(store, tmp_path):
    for days in [2, 5, 15, 31]:
        store.insert_event(
            event(tmp_path, f"{days}-days", created=time.time() - days * 86400), b"jpeg"
        )
    store.purge(30, 100000)
    assert {item["id"] for item in store.events()} == {"2-days", "5-days", "15-days"}
    assert not (tmp_path / "31-days.jpg").exists()
    store.purge(7, 100000)
    assert {item["id"] for item in store.events()} == {"2-days", "5-days"}
    assert not (tmp_path / "15-days.jpg").exists()
    store.purge(3, 100000)
    assert {item["id"] for item in store.events()} == {"2-days"}
    assert not (tmp_path / "5-days.jpg").exists()


def test_rule_creation_order_survives_edits_deletion_and_restart(tmp_path):
    path = tmp_path / "rules.db"
    store = Store(path)
    store.save_camera({"id": "cam", "name": "camera"})
    for rid in ("oldest", "middle", "newest"):
        store.save_rule({"id": rid, "camera_id": "cam", "name": rid})
    store.save_rule({"id": "oldest", "camera_id": "cam", "name": "renamed"})
    assert [r["id"] for r in store.rules(newest_first=True)] == ["newest", "middle", "oldest"]
    store.delete_rule("middle")
    store.close()
    store = Store(path)
    try:
        assert [r["id"] for r in store.rules("cam", newest_first=True)] == ["newest", "oldest"]
        assert [r["id"] for r in store.rules("cam")] == ["oldest", "newest"]
    finally:
        store.close()


def test_legacy_timezone_default_preserves_account_cameras_rules_and_event_times(tmp_path):
    path = tmp_path / "timezone.db"
    store = Store(path)
    settings = store.get("settings")
    settings.pop("timezone")
    settings["preview_resolution"] = "1920x1080"
    settings["retention_days"] = 30
    store.set("settings", settings)
    store.save_camera({"id": "cam", "name": "客厅"})
    store.save_rule({"id": "rule", "camera_id": "cam", "name": "原有规则"})
    original_event = {**event(tmp_path, "utc-event", created=1770000000), "timestamp": "2026-02-02T02:40:00+00:00"}
    store.insert_event(original_event, b"jpeg")
    username, password_hash = store.get("username"), store.get("password_hash")
    cameras, rules, events = store.cameras(), store.rules(), store.events()
    store.close()
    store = Store(path)
    try:
        assert store.get("settings") == {**settings, "timezone": "Asia/Shanghai"}
        assert store.get("username") == username
        assert store.get("password_hash") == password_hash
        assert store.cameras() == cameras and store.rules() == rules
        assert store.events() == events
        store.set("settings", {**store.get("settings"), "timezone": "America/New_York"})
    finally:
        store.close()
    store = Store(path)
    try:
        assert store.get("settings")["timezone"] == "America/New_York"
        assert store.events() == events
    finally:
        store.close()


def test_event_keyset_pagination_keeps_equal_timestamps_and_new_inserts(store, tmp_path):
    for index in range(125):
        store.insert_event(event(tmp_path, f"e{index:04}", created=1000 + index // 25))
    first = store.event_page(limit=30)
    assert first["total"] == 125 and first["has_more"]
    collected = first["items"]
    # A new event above the cursor must not shift later pages or duplicate data.
    store.insert_event(event(tmp_path, "later", created=1010))
    while True:
        row = collected[-1]
        page = store.event_page(cursor=(row["created"], row["id"]), limit=30)
        assert page["total"] == 126
        collected.extend(page["items"])
        if not page["has_more"]:
            break
    assert len(collected) == len({row["id"] for row in collected}) == 125
    assert [row["id"] for row in collected] == [f"e{i:04}" for i in reversed(range(125))]


def test_event_range_filters_page_counts_and_complete_day_histogram(store, tmp_path):
    for index in range(620):
        item = event(tmp_path, f"e{index:04}", created=1000 + index)
        item["camera_id"] = "a" if index % 2 else "b"
        item["target_type"] = "person" if index % 3 else "cat"
        store.insert_event(item)
    page = store.event_page("a", target_type="person", start=1100, end=1400, limit=20)
    expected = [i for i in range(100, 400) if i % 2 and i % 3]
    assert page["total"] == len(expected)
    assert len(page["items"]) == 20
    assert all(1100 <= item["created"] < 1400 for item in page["items"])
    histogram = store.event_timeline(1000, 2000)
    assert histogram == {0: 300, 1: 300, 2: 20}
    filtered = store.event_timeline(1100, 1400, "a", target_type="person")
    assert sum(filtered.values()) == len(expected)
    assert store.event_summary() == {"total": 620, "oldest": 1000, "newest": 1619, "event_bytes": 2480}


def test_vlm_interval_applies_globally_and_survives_restart(store,tmp_path):
    for eid,camera in [('one','camera-a'),('two','camera-b'),('three','camera-a')]:
        store.insert_event({**event(tmp_path,eid), 'camera_id':camera,'ai_status':'pending'},b'jpeg')
    first=store.claim_event_ai_job(60,now=1000)
    assert first and first['ai_started_at']==1000
    store.update_event_ai_title(first['id'],'标题','done')
    assert store.claim_event_ai_job(60,now=1059) is None
    other=Store(tmp_path/'app.db')
    try:
        assert other.claim_event_ai_job(120,now=1060) is None
        second=other.claim_event_ai_job(60,now=1060)
        assert second['camera_id']!=first['camera_id']
        assert other.claim_event_ai_job(0,now=1060) is not None
    finally:other.close()


def test_late_event_persistence_after_switch_off_is_paused(store,tmp_path):
    settings=store.get('settings');settings['large_model']['enabled']=False;store.set('settings',settings)
    store.insert_event({**event(tmp_path,'late'),'ai_status':'pending'},b'jpeg')
    assert store.event('late')['ai_status']=='paused'
    assert store.claim_event_ai_job() is None
    store.recover_event_ai_jobs()
    assert store.claim_event_ai_job()['id']=='late'
