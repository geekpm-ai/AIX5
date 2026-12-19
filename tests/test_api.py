import asyncio
import base64
import threading
import time
from unittest.mock import AsyncMock

import httpx
import cv2
import numpy as np
import pytest

from aix5_ai import main, webrtc
from aix5_ai.hw_capture import HardwareManager, HardwareCapture
from aix5_ai.rules import RuleEngine
from aix5_ai.store import Store


@pytest.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.setenv("AIX5_EVENT_VLM_ENABLED", "0")
    # API unit tests may run on the live board: never bind its discovery/RTSP
    # ports or start external services.
    monkeypatch.setattr(main.onvif_gateway, "start_discovery", AsyncMock())
    monkeypatch.setattr(main.RtspOutputManager, "start", AsyncMock())
    monkeypatch.setattr(main, "hbm_runtime", None)
    monkeypatch.setattr(main, "inference_executor", None)
    # Keep API tests independent of whichever LAN interface is active on the
    # workstation. Individual address-reconciliation tests override this.
    monkeypatch.setattr(main, "_local_ipv4", lambda: None)
    monkeypatch.setattr(main, "Store", lambda: Store(tmp_path / "app.db"))
    manager = HardwareManager()
    monkeypatch.setattr(main, "manager", manager)
    monkeypatch.setattr(webrtc, "manager", manager)
    monkeypatch.setattr(main, "engine", RuleEngine())
    monkeypatch.setattr(main, "tasks", {})
    monkeypatch.setattr(main, "inference_sem", asyncio.Semaphore(1))
    monkeypatch.setattr(main, "camera_lock", asyncio.Lock())
    monkeypatch.setattr(main, "EVENTS", tmp_path)

    async def idle_capture(self):
        self.set_status("running")
        await asyncio.Event().wait()

    monkeypatch.setattr(HardwareCapture, "read_once", idle_capture)
    await main.startup()
    password = (
        (tmp_path / "initial-admin.txt").read_text().splitlines()[1].split("：", 1)[1]
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=main.app), base_url="http://test"
    ) as session:
        session.initial_password = password
        yield session
    await main.shutdown()


async def login(client):
    result = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": client.initial_password},
    )
    assert result.status_code == 200
    return result


async def test_auth_cookie_password_change_and_logout(client):
    assert (await client.get("/api/cameras")).status_code == 401
    result = await login(client)
    assert "HttpOnly" in result.headers["set-cookie"]
    assert "session" not in result.json()
    old = client.cookies.get("aix5_session")
    assert (
        await client.post(
            "/api/auth/password",
            json={"current_password": "wrong", "new_password": "new-password"},
        )
    ).status_code == 400
    result = await client.post(
        "/api/auth/password",
        json={
            "current_password": client.initial_password,
            "new_password": "new-password",
        },
    )
    assert result.status_code == 200
    assert client.cookies.get("aix5_session") != old
    assert not main.store.valid_session(old)
    assert (await client.get("/api/cameras")).status_code == 200
    assert (await client.post("/api/auth/logout")).status_code == 200
    assert (await client.get("/api/cameras")).status_code == 401
    assert (
        await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": client.initial_password},
        )
    ).status_code == 401
    assert (
        await client.post(
            "/api/auth/login", json={"username": "admin", "password": "new-password"}
        )
    ).status_code == 200


async def test_onvif_services_use_account_and_subscription_action(client):
    await login(client)
    envelope = '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"><s:Body><td:GetCapabilities xmlns:td="http://www.onvif.org/ver10/device/wsdl"/></s:Body></s:Envelope>'
    unauthorized = await client.post("/onvif/device_service", content=envelope)
    assert unauthorized.status_code == 401
    credentials = base64.b64encode(f"admin:{client.initial_password}".encode()).decode()
    response = await client.post(
        "/onvif/device_service",
        content=envelope,
        headers={"Authorization": f"Basic {credentials}"},
    )
    assert response.status_code == 200
    assert "GetCapabilitiesResponse" in response.text
    wsse = '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" xmlns:wsse="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-secext-1.0.xsd"><s:Header><wsse:Security><wsse:UsernameToken><wsse:Username>admin</wsse:Username><wsse:Password Type="...#PasswordDigest">arbitrary-digest</wsse:Password><wsse:Nonce>arbitrary-nonce</wsse:Nonce><wsu:Created xmlns:wsu="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-utility-1.0.xsd">2026-10-18T00:00:00Z</wsu:Created></wsse:UsernameToken></wsse:Security></s:Header><s:Body><td:GetCapabilities xmlns:td="http://www.onvif.org/ver10/device/wsdl"/></s:Body></s:Envelope>'
    digest_response = await client.post(
        "/onvif/device_service", content=wsse
    )
    assert digest_response.status_code == 401
    # Existing hash-only accounts are provisioned by a verified web login.
    main.store.set("onvif_credential", None)
    await login(client)
    assert main.store.onvif_password() == client.initial_password
    from lxml import etree
    from zeep.wsse.username import UsernameToken

    signed = etree.fromstring(envelope.encode())
    UsernameToken("admin", client.initial_password, use_digest=True).apply(signed, {})
    valid_digest = await client.post("/onvif/device_service", content=etree.tostring(signed))
    assert valid_digest.status_code == 200
    replayed = await client.post("/onvif/device_service", content=etree.tostring(signed))
    assert replayed.status_code == 401


async def test_onvif_public_addresses_follow_request_host_after_address_change(client):
    """Advertised ONVIF/RTSP endpoints must use the address clients reached.

    ``base_url`` can outlive a DHCP lease (for example, after moving the board
    after an address lease change).  A Home Assistant client then reaches the service using
    the new Host header; every XAddr, PullPoint reference and RTSP URI must be
    rebuilt from that request rather than exposing the stale saved address.
    """

    await login(client)
    saved = main.store.get("settings")
    saved["base_url"] = "http://198.51.100.141:8080"
    main.store.set("settings", saved)
    camera = await client.post(
        "/api/cameras",
        json={
            "name": "地址变化测试",
            "rtsp_url": "rtsp://camera.example/live",
            "enabled": True,
        },
    )
    assert camera.status_code == 200
    cid = camera.json()["id"]
    await asyncio.sleep(0)
    credentials = base64.b64encode(
        f"admin:{client.initial_password}".encode()
    ).decode()
    auth_headers = {"Authorization": f"Basic {credentials}"}
    envelope = (
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
        "<s:Body><td:GetCapabilities "
        'xmlns:td="http://www.onvif.org/ver10/device/wsdl"/>'
        "</s:Body></s:Envelope>"
    )
    # Supplying an absolute URL makes ASGITransport expose the new DHCP host
    # through Request.base_url, while the saved setting intentionally remains
    # stale.
    capabilities = await client.post(
        "http://198.51.100.6:8080/onvif/device_service",
        content=envelope,
        headers=auth_headers,
    )
    assert capabilities.status_code == 200
    assert "http://198.51.100.6:8080/onvif/" in capabilities.text
    assert "198.51.100.141" not in capabilities.text

    subscribe = (
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
        '<s:Body><tev:CreatePullPointSubscription '
        'xmlns:tev="http://www.onvif.org/ver10/events/wsdl">'
        "</tev:CreatePullPointSubscription></s:Body></s:Envelope>"
    )
    subscription = await client.post(
        "http://198.51.100.6:8080/onvif/events_service",
        content=subscribe,
        headers=auth_headers,
    )
    assert subscription.status_code == 200
    assert "http://198.51.100.6:8080/onvif/events/subscriptions/" in subscription.text
    assert "198.51.100.141" not in subscription.text
    public = await client.get("/api/settings")
    assert public.status_code == 200
    assert public.json()["base_url"] == "http://198.51.100.6:8080"
    events = await client.get("/api/events")
    assert events.status_code == 200
    assert all(
        "198.51.100.141" not in str(item.get("screenshot_url", ""))
        and "198.51.100.6:8080" in str(item.get("screenshot_url", ""))
        for item in events.json()
    )

    stream = (
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
        '<s:Body><tr:GetStreamUri '
        'xmlns:tr="http://www.onvif.org/ver10/media/wsdl">'
        f'<tr:ProfileToken>aix5-profile-{cid}</tr:ProfileToken>'
        "</tr:GetStreamUri></s:Body></s:Envelope>"
    )
    stream_response = await client.post(
        "http://198.51.100.6:8080/onvif/media_service",
        content=stream,
        headers=auth_headers,
    )
    assert stream_response.status_code == 200
    assert f"rtsp://198.51.100.6:8554/aix5/{cid}" in stream_response.text
    assert "198.51.100.141" not in stream_response.text


async def test_saved_private_base_url_reconciles_to_active_interface(client, monkeypatch):
    await login(client)
    settings = main.store.get("settings")
    settings["base_url"] = "http://198.51.100.141:8080"
    main.store.set("settings", settings)
    monkeypatch.setattr(main, "_local_ipv4", lambda: "198.51.100.6")

    updated = main._reconcile_saved_base_url()
    assert updated["base_url"] == "http://198.51.100.6:8080"
    assert main.store.get("settings")["base_url"] == "http://198.51.100.6:8080"

    # A DNS/public origin is an intentional deployment choice and must not be
    # replaced by whichever interface happens to be active locally.
    settings["base_url"] = "https://edge.example.invalid:8443"
    main.store.set("settings", settings)
    assert main._reconcile_saved_base_url()["base_url"] == settings["base_url"]


async def test_camera_patch_enable_disable_and_config_export(client):
    await login(client)
    response = await client.post(
        "/api/cameras",
        json={
            "name": "c",
            "rtsp_url": "rtsp://user:secret@localhost/test",
            "enabled": False,
        },
    )
    cid = response.json()["id"]
    assert response.json()["status"] == "disabled"
    assert main.manager.workers[cid].task is None
    assert (
        await client.patch("/api/cameras/" + cid, json={"enabled": True})
    ).status_code == 200
    await asyncio.sleep(0)
    assert main.manager.cameras[cid]["status"] == "running"
    main.manager.cameras[cid]["last_frame"] = b"not-serializable"
    assert (
        await client.patch(
            "/api/cameras/" + cid + "/labels",
            json={"enabled_labels": ["person", "car"]},
        )
    ).status_code == 200
    assert (
        await client.patch("/api/cameras/" + cid, json={"enabled": False})
    ).status_code == 200
    assert main.manager.workers[cid].task is None
    assert (await client.post("/api/cameras/" + cid + "/reconnect")).status_code == 409
    exported = await client.get("/api/settings/export")
    assert exported.status_code == 200
    assert "secret" not in exported.text
    assert "last_frame" not in exported.text
    assert (await client.delete("/api/cameras/" + cid)).status_code == 200
    assert not main.manager.cameras


@pytest.mark.parametrize(
    "body",
    [
        {"name": "c", "rtsp_url": ""},
        {"name": "c", "rtsp_url": "rtsp://localhost", "enabled_labels": ["fire"]},
        {"name": "c", "rtsp_url": "rtsp://localhost:99999/test"},
    ],
)
async def test_camera_validation(client, body):
    await login(client)
    assert (await client.post("/api/cameras", json=body)).status_code == 422


async def test_partial_patch_validates_merged_config(client):
    await login(client)
    response = await client.post(
        "/api/cameras",
        json={"name": "c", "rtsp_url": "rtsp://localhost", "enabled": False},
    )
    cid = response.json()["id"]
    for patch in [{"preview_fps": 0}, {"name": None}, {"rtsp_url": ""}]:
        assert (
            await client.patch("/api/cameras/" + cid, json=patch)
        ).status_code == 422
    result = await client.patch("/api/cameras/" + cid, json={"name": "renamed"})
    assert result.status_code == 200
    assert result.json()["rtsp_url"] == "rtsp://localhost"


async def test_inference_retries_and_observes_camera_model_change(client, monkeypatch):
    await login(client)
    cid = (
        await client.post(
            "/api/cameras", json={"name": "c", "rtsp_url": "rtsp://localhost"}
        )
    ).json()["id"]
    await asyncio.sleep(0)
    called = []

    class Detector:
        def __init__(self, model_id):
            self.model_id = model_id

        def infer(self, image):
            called.append(self.model_id)
            return {"latency_ms": 1, "detections": []}

    monkeypatch.setattr(main, "get_detector", Detector)
    image = np.zeros((16, 16, 3), np.uint8)
    await main.manager.on_frame(main.manager.cameras[cid], None, image)

    async def wait_calls(count):
        while len(called) < count:
            await asyncio.sleep(0.01)

    await asyncio.wait_for(wait_calls(1), 2)
    assert called == ["yolo11n"]
    await client.patch("/api/cameras/" + cid, json={"model_id": "yolo11m"})
    await asyncio.sleep(0.21)
    await main.manager.on_frame(main.manager.cameras[cid], None, image)
    await asyncio.wait_for(wait_calls(2), 2)
    assert called[-1] == "yolo11m"


async def test_cancelled_bpu_thread_keeps_semaphore_until_finished():
    entered, release = threading.Event(), threading.Event()
    semaphore = asyncio.Semaphore(1)

    def blocking():
        entered.set()
        release.wait(timeout=2)

    async def work():
        async with semaphore:
            await main.run_worker(blocking)

    task = asyncio.create_task(work())
    await asyncio.to_thread(entered.wait, 1)
    task.cancel()
    await asyncio.sleep(0.01)
    assert semaphore.locked()
    release.set()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert not semaphore.locked()


@pytest.mark.parametrize("capture_jpeg", [None, b"unannotated-capture"])
async def test_rule_event_saves_boxes_on_inference_frame_without_changing_preview(
    client, monkeypatch, capture_jpeg
):
    await login(client)
    cid = (
        await client.post(
            "/api/cameras", json={"name": "c", "rtsp_url": "rtsp://localhost"}
        )
    ).json()["id"]
    await asyncio.sleep(0)
    response = await client.post(
        f"/api/cameras/{cid}/rules",
        json={
            "name": "全图区域",
            "target_labels": ["person"],
            "min_hits": 1,
            "zone": [[0, 0], [1, 0], [1, 1], [0, 1]],
        },
    )
    assert response.status_code == 200

    class Detector:
        def infer(self, image):
            return {
                "latency_ms": 1,
                "detections": [
                    {"class_id": 0, "confidence": 0.9, "bbox": [24, 28, 100, 92]}
                ],
            }

    monkeypatch.setattr(main, "get_detector", lambda _: Detector())
    main.manager.frames[cid] = b"unrelated-preview"
    camera = main.manager.cameras[cid]
    frame = np.full((120, 160, 3), (32, 40, 48), np.uint8)
    original = frame.copy()
    main.manager.images[cid] = frame
    main.manager.frame_queues[cid].put_nowait(
        (frame, capture_jpeg, main.manager.generations[cid])
    )

    async def wait_event():
        while not main.store.events():
            await asyncio.sleep(0.01)

    await asyncio.wait_for(wait_event(), 2)
    event = main.store.events()[0]
    from pathlib import Path

    image = Path(event["image_path"]).read_bytes()
    decoded = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
    assert decoded.shape == frame.shape
    # Event JPEGs remain clean. Detection geometry is returned as metadata for
    # the browser overlay and the VLM receives the unannotated image.
    blue, green, red = np.moveaxis(decoded.astype(np.int16), -1, 0)
    assert not ((red > 150) & (red - green > 50) & (red - blue > 50)).any()
    assert np.max(np.abs(decoded[60, 60].astype(int) - original[60, 60])) < 5
    assert np.array_equal(frame, original)
    assert main.manager.images[cid] is frame
    assert main.manager.frames[cid] == b"unrelated-preview"
    response_image = await client.get(f"/api/events/{event['id']}/image")
    assert response_image.status_code == 200
    assert response_image.headers["content-type"] == "image/jpeg"
    assert response_image.content == image
    assert camera["detection_payload"]["detections"][0]["bbox"] == [24, 28, 100, 92]
    assert event["bboxes"] == [[24, 28, 100, 92]]
    assert event["frame_width"] == frame.shape[1]
    assert event["frame_height"] == frame.shape[0]
    assert event["rule_id"] == response.json()["id"]
    assert camera["present"]["person"]


async def test_storage_status_and_cleanup_only_remove_orphans(client):
    await login(client)
    events_dir = main.store.root / "events"
    events_dir.mkdir(exist_ok=True)
    orphan = events_dir / "orphan.jpg"
    temporary = main.store.root / ".event-crash"
    orphan.write_bytes(b"orphan")
    temporary.write_bytes(b"temporary")
    status = await client.get("/api/storage/status")
    assert status.status_code == 200
    assert status.json()["garbage_files"] >= 2
    cleaned = await client.post("/api/storage/cleanup")
    assert cleaned.status_code == 200
    assert cleaned.json()["deleted_files"] >= 2
    assert not orphan.exists() and not temporary.exists()


async def test_rule_sensor_lifecycle_and_name_only_change_preserve_active_state(client):
    await login(client)
    camera = await client.post(
        "/api/cameras", json={"name": "入口", "rtsp_url": "rtsp://localhost"}
    )
    cid = camera.json()["id"]
    await asyncio.sleep(0)
    sid = await main.onvif_events.subscribe()
    values = {"name": "有人或猫进入", "target_labels": ["person", "cat"], "min_hits": 1}
    response = await client.post(f"/api/cameras/{cid}/rules", json=values)
    assert response.status_code == 200
    rule = response.json()
    rid = rule["id"]
    added = await main.onvif_events.pull(sid, timeout=0)
    assert [(n.rule_id, n.property_operation, n.inside) for n in added] == [
        (rid, "Initialized", False)
    ]
    events, _ = main.engine.evaluate(
        cid, [{"label": "person", "confidence": 0.95, "bbox": [1, 1, 5, 5]}],
        [rule], time.time(), image_size=(10, 10),
    )
    assert len(events) == 1
    main.onvif_events.publish_trigger(cid, events[0])
    await main.onvif_events.pull(sid, timeout=0)
    active_before = main.engine.active_rules(cid)

    renamed = await client.patch(f"/api/rules/{rid}", json={**values, "name": "入口 <有人> & 猫"})
    assert renamed.status_code == 200
    changed = await main.onvif_events.pull(sid, timeout=0)
    assert len(changed) == 1
    assert changed[0].inside and changed[0].rule_id == rid
    assert changed[0].rule_name == "入口 <有人> & 猫"
    assert main.engine.active_rules(cid) == active_before

    disabled = await client.patch(
        f"/api/rules/{rid}", json={**values, "enabled": False}
    )
    assert disabled.status_code == 200
    cleared = await main.onvif_events.pull(sid, timeout=0)
    assert cleared and all(not n.inside and n.property_operation != "Deleted" for n in cleared)
    catalog = main.onvif_events.snapshot()["rules"]
    assert len(catalog) == 1 and not catalog[0]["inside"]
    assert (await client.delete(f"/api/rules/{rid}")).status_code == 200
    deleted = await main.onvif_events.pull(sid, timeout=0)
    assert len(deleted) == 1 and deleted[0].property_operation == "Deleted"
    assert not main.onvif_events.snapshot()["rules"]


async def test_camera_delete_removes_only_its_rule_sensors_and_analytics_is_authenticated(client):
    await login(client)
    camera_ids = []
    for name in ("门口", "后院"):
        result = await client.post(
            "/api/cameras", json={"name": name, "rtsp_url": "rtsp://localhost"}
        )
        cid = result.json()["id"]
        camera_ids.append(cid)
        assert (await client.post(
            f"/api/cameras/{cid}/rules", json={"name": name + "规则", "target_labels": ["person"]}
        )).status_code == 200
    sid = await main.onvif_events.subscribe()
    await main.onvif_events.pull(sid, timeout=0)
    assert (await client.delete(f"/api/cameras/{camera_ids[0]}")).status_code == 200
    deleted = await main.onvif_events.pull(sid, timeout=0)
    assert len(deleted) == 1 and deleted[0].property_operation == "Deleted"
    assert deleted[0].camera_id == camera_ids[0]
    assert [x["camera_id"] for x in main.onvif_events.snapshot()["rules"]] == camera_ids[1:]
    body = (
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" '
        'xmlns:a="http://www.onvif.org/ver20/analytics/wsdl"><s:Body><a:GetRules>'
        f'<a:ConfigurationToken>aix5-analytics-{camera_ids[1]}</a:ConfigurationToken>'
        '</a:GetRules></s:Body></s:Envelope>'
    )
    assert (await client.post("/onvif/analytics_service", content=body)).status_code == 401
    response = await client.post(
        "/onvif/analytics_service", content=body, auth=("admin", client.initial_password)
    )
    assert response.status_code == 200 and "后院规则" in response.text


async def test_rule_condition_edit_during_event_persistence_cannot_publish_old_trigger(
    client, monkeypatch
):
    await login(client)
    cid = (await client.post(
        "/api/cameras", json={"name": "c", "rtsp_url": "rtsp://localhost"}
    )).json()["id"]
    values = {"name": "规则", "target_labels": ["person"], "min_hits": 1,
              "confidence_threshold": 0.5}
    rule = (await client.post(f"/api/cameras/{cid}/rules", json=values)).json()
    sid = await main.onvif_events.subscribe()
    await main.onvif_events.pull(sid, timeout=0)

    class Detector:
        def infer(self, image):
            return {"latency_ms": 1, "detections": [
                {"class_id": 0, "confidence": 0.9, "bbox": [2, 2, 10, 14]}
            ]}

    entered, release = threading.Event(), threading.Event()
    original_insert = main.store.insert_event

    def persist(event, image):
        original_insert(event, image)
        entered.set()
        release.wait(timeout=3)

    monkeypatch.setattr(main, "get_detector", lambda _: Detector())
    monkeypatch.setattr(main, "make_event_snapshot", lambda *_: b"frame")
    monkeypatch.setattr(main.store, "insert_event", persist)
    main.manager.frame_queues[cid].put_nowait(
        (np.zeros((16, 16, 3), np.uint8), None, main.manager.generations[cid])
    )
    try:
        assert await asyncio.to_thread(entered.wait, 2)
        response = await client.patch(
            f"/api/rules/{rule['id']}",
            json={**values, "confidence_threshold": 0.99},
        )
        assert response.status_code == 200
        release.set()
        await asyncio.sleep(0.1)
        notifications = await main.onvif_events.pull(sid, timeout=0)
        assert not any(item.inside for item in notifications)
        assert not main.onvif_events.snapshot()["active"]
    finally:
        release.set()


async def test_analysis_fps_is_not_raised_when_viewers_are_present(client, monkeypatch):
    await login(client)
    cid = (
        await client.post(
            "/api/cameras",
            json={"name": "c", "rtsp_url": "rtsp://localhost", "analysis_fps": 1},
        )
    ).json()["id"]
    await asyncio.sleep(0)
    calls = []

    class Detector:
        def infer(self, image):
            calls.append(1)
            return {"detections": []}

    monkeypatch.setattr(main, "get_detector", lambda _: Detector())
    monkeypatch.setattr(main, "peer_connections", {object()})
    for _ in range(5):
        main.manager._publish_analysis(
            main.manager.cameras[cid],
            None,
            np.zeros((16, 16, 3), np.uint8),
            time.monotonic(),
        )
        await asyncio.sleep(0.05)
    assert len(calls) == 1


async def test_camera_order_updates_preview_without_restarting_workers(client):
    await login(client)
    ids = []
    for index in range(3):
        response = await client.post(
            "/api/cameras",
            json={"name": f"camera-{index}", "rtsp_url": "rtsp://localhost"},
        )
        ids.append(response.json()["id"])
    await asyncio.sleep(0)
    workers = {cid: main.manager.workers[cid].task for cid in ids}
    reordered = [ids[2], ids[0], ids[1]]
    result = await client.put("/api/cameras/order", json={"camera_ids": reordered})
    assert result.status_code == 200
    assert [c["id"] for c in result.json()] == reordered
    assert [c["id"] for c in (await client.get("/api/cameras")).json()] == reordered
    assert [
        c["id"] for c in (await client.get("/api/system/status")).json()["cameras"]
    ] == reordered
    assert [c["id"] for c in main.store.cameras()] == reordered
    assert all(
        main.manager.workers[cid].task is workers[cid] and not workers[cid].done()
        for cid in ids
    )
    for invalid, status in [
        ([ids[0]], 409),
        ([ids[0], ids[0]], 422),
        ([ids[0], ids[1], "missing"], 409),
    ]:
        response = await client.put("/api/cameras/order", json={"camera_ids": invalid})
        assert response.status_code == status
    assert [c["id"] for c in main.store.cameras()] == reordered


async def test_camera_order_requires_authentication(client):
    assert (
        await client.put("/api/cameras/order", json={"camera_ids": []})
    ).status_code == 401


async def test_system_preferences_merge_and_survive_other_settings_updates(client):
    await login(client)
    response = await client.patch(
        "/api/settings", json={"preview_resolution": "1920x1080", "retention_days": 30}
    )
    assert response.status_code == 200
    assert main.manager.preview_resolution == "1920x1080"
    stored = main.store.get("settings")
    assert stored["retention_days"] == 30
    assert stored["max_event_storage_mb"] == 2048
    assert (
        await client.patch(
            "/api/settings",
            json={"base_url": "http://device:8080"},
        )
    ).status_code == 200
    settings = (await client.get("/api/settings")).json()
    assert settings["preview_resolution"] == "1920x1080"
    assert settings["retention_days"] == 30
    for value in [3, 7, 30]:
        assert (
            await client.patch("/api/settings", json={"retention_days": value})
        ).status_code == 200
    for invalid in [
        {"retention_days": 1},
        {"retention_days": 31},
        {"preview_resolution": "1280x720"},
        {"preview_resolution": None},
    ]:
        assert (await client.patch("/api/settings", json=invalid)).status_code == 422


async def test_single_account_can_change_username_and_password_together(client):
    await login(client)
    account = (await client.get("/api/auth/account")).json()
    assert account == {"username": "admin", "single_user": True}
    old_session = client.cookies.get("aix5_session")
    assert (
        await client.patch(
            "/api/auth/account",
            json={
                "username": "new-admin",
                "new_password": "new-password",
                "current_password": "wrong",
            },
        )
    ).status_code == 400
    assert main.store.valid_session(old_session)
    response = await client.patch(
        "/api/auth/account",
        json={
            "username": "new-admin",
            "new_password": "new-password",
            "current_password": client.initial_password,
        },
    )
    assert response.status_code == 200
    assert response.json()["username"] == "new-admin"
    assert main.store.onvif_password() == "new-password"
    assert not main.store.valid_session(old_session)
    assert (await client.get("/api/cameras")).status_code == 200
    await client.post("/api/auth/logout")
    for username, password in [
        ("admin", client.initial_password),
        ("new-admin", client.initial_password),
        ("admin", "new-password"),
    ]:
        assert (
            await client.post(
                "/api/auth/login", json={"username": username, "password": password}
            )
        ).status_code == 401
    assert (
        await client.post(
            "/api/auth/login",
            json={"username": "new-admin", "password": "new-password"},
        )
    ).status_code == 200
    assert (
        main.store.db.execute(
            "SELECT COUNT(*) FROM kv WHERE key='username'"
        ).fetchone()[0]
        == 1
    )


async def test_account_username_only_and_password_only_changes(client):
    await login(client)
    old_hash = main.store.get("password_hash")
    response = await client.patch(
        "/api/auth/account",
        json={"username": " renamed ", "current_password": client.initial_password},
    )
    assert response.status_code == 200
    assert main.store.get("username") == "renamed"
    assert main.store.get("password_hash") == old_hash
    assert main.store.onvif_password() == client.initial_password
    response = await client.patch(
        "/api/auth/account",
        json={
            "new_password": "changed-password",
            "current_password": client.initial_password,
        },
    )
    assert response.status_code == 200
    assert main.store.get("username") == "renamed"
    assert main.store.get("password_hash") != old_hash
    assert main.store.onvif_password() == "changed-password"


async def test_account_rejects_empty_username_and_missing_change(client):
    await login(client)
    for body in [{"username": "   "}, {"username": "name:part"}, {"new_password": "short"}, {}]:
        response = await client.patch(
            "/api/auth/account",
            json={**body, "current_password": client.initial_password},
        )
        assert response.status_code == 422


async def test_software_fallback_policy_is_explicit_and_defaults_off(client):
    await login(client)
    settings = (await client.get("/api/settings")).json()
    assert settings["allow_software_fallback"] is False
    assert main.manager.allow_software_fallback is False
    assert (
        await client.patch("/api/settings", json={"allow_software_fallback": True})
    ).status_code == 200
    assert main.manager.allow_software_fallback is True
    assert (
        await client.patch("/api/settings", json={"allow_software_fallback": False})
    ).status_code == 200
    assert main.manager.allow_software_fallback is False
    assert (await client.get("/api/audio/status")).status_code == 200


async def test_network_status_and_remote_access_configuration(client):
    await login(client)
    network = await client.get("/api/network/status")
    assert network.status_code == 200
    assert {"interfaces", "ipv4", "ipv6"} <= network.json().keys()
    settings = (await client.get("/api/settings")).json()
    assert settings["remote_access"]["enabled"] is False
    assert settings["remote_access"]["credential_configured"] is False
    assert "credential" not in settings["remote_access"]
    assert (await client.patch("/api/remote-access", json={"enabled": True, "hostname": "camera.example.com"})).status_code == 422
    saved = await client.patch(
        "/api/remote-access",
        json={"enabled": False, "provider": "cloudflare", "hostname": "camera.example.com", "credential": "test-token"},
    )
    assert saved.status_code == 200, saved.text
    assert saved.json()["credential_configured"] is True
    assert saved.json()["hostname"] == "camera.example.com"
    assert "test-token" not in saved.text
    remote = await client.get("/api/remote-access")
    assert remote.json()["credential_configured"] is True


async def test_rule_options_use_camera_model_defaults_and_enabled_targets(client, monkeypatch):
    assert (await client.get("/api/rules")).status_code == 401
    assert (await client.get("/api/cameras/unknown/rule-options")).status_code == 401
    await login(client)
    monkeypatch.setitem(main.MODELS["yolo11m"], "confidence_threshold", 0.45)
    cameras = []
    for model, labels in (("yolo11n", ["person", "cat"]), ("yolo11m", ["car"])):
        response = await client.post("/api/cameras", json={
            "name": model, "rtsp_url": "rtsp://localhost/test", "enabled": False,
            "model_id": model, "enabled_labels": labels,
        })
        assert response.status_code == 200
        cameras.append(response.json())
    for camera, threshold, labels in zip(cameras, [0.35, 0.45], [["person", "cat"], ["car"]]):
        result = (await client.get(f"/api/cameras/{camera['id']}/rule-options")).json()
        assert result["model_id"] == camera["model_id"]
        assert result["model_name"] == main.MODELS[camera["model_id"]]["name"]
        assert result["confidence_threshold"] == result["default_confidence_threshold"] == threshold
        assert result["min_confidence_threshold"] == threshold
        assert [item["id"] for item in result["enabled_labels"]] == labels
        assert all(item["name"] for item in result["enabled_labels"])
        assert [event["requires_zone"] for event in result["event_types"]] == [False, True]
        created = await client.post(f"/api/cameras/{camera['id']}/rules", json={"name": "默认规则", "target_labels": labels})
        assert created.status_code == 200
        assert created.json()["confidence_threshold"] == threshold
        rejected = await client.post(f"/api/cameras/{camera['id']}/rules", json={"name": "无效低阈值", "target_labels": labels, "confidence_threshold": threshold - 0.1})
        assert rejected.status_code == 422
    assert (await client.get("/api/cameras/unknown/rule-options")).status_code == 404


async def test_global_rules_newest_first_and_partial_rename_preserves_legacy_conditions(client):
    await login(client)
    cid = (await client.post("/api/cameras", json={"name": "客厅", "rtsp_url": "rtsp://localhost/test", "enabled": False, "enabled_labels": ["person"]})).json()["id"]
    legacy = {
        "id": "legacy-rule", "camera_id": cid, "name": "原有规则", "enabled": True,
        "target_labels": ["cat"], "confidence_threshold": 0.2, "min_hits": 4,
        "clear_seconds": 7, "cooldown_seconds": 120, "zone": [[0, 0], [1, 0], [0, 1]],
    }
    main.store.save_rule(legacy)
    newer = (await client.post(f"/api/cameras/{cid}/rules", json={"name": "新规则", "target_labels": ["person"], "confidence_threshold": 0.6})).json()
    rename = await client.patch("/api/rules/legacy-rule", json={"name": "只改名称"})
    assert rename.status_code == 200, rename.text
    assert rename.json() == {**legacy, "name": "只改名称", "absence_seconds": None}
    listing = (await client.get("/api/rules")).json()
    assert [r["id"] for r in listing] == [newer["id"], "legacy-rule"]
    assert all(r["camera_name"] == "客厅" for r in listing)
    assert listing[0]["confidence_threshold"] == 0.6
    for update in ({"confidence_threshold": 0.25}, {"min_hits": 0}, {"zone": [[0, 0]]}, {"name": None}, {"target_labels": ["cat", "dog"]}):
        response = await client.patch("/api/rules/legacy-rule", json=update)
        assert response.status_code == 422, response.text
    assert (await client.get("/api/rules")).json()[1]["confidence_threshold"] == 0.2
    assert (await client.patch(f"/api/rules/{newer['id']}", json={"name": "新规则改名"})).json()["confidence_threshold"] == 0.6


async def test_timezone_settings_persist_validate_and_do_not_rewrite_utc_events(client):
    await login(client)
    original_settings = (await client.get("/api/settings")).json()
    assert original_settings["timezone"] == "Asia/Shanghai"
    settings_without_timezone = main.store.get("settings")
    settings_without_timezone.pop("timezone")
    main.store.set("settings", settings_without_timezone)
    assert (await client.get("/api/settings")).json()["timezone"] == "Asia/Shanghai"
    entry = {"id": "timezone-event", "camera_id": "camera", "created": time.time(),
             "timestamp": "2026-10-18T08:00:00+00:00", "image_path": str(main.EVENTS / "timezone-event.jpg"), "size": 4}
    main.store.insert_event(entry, b"jpeg")
    original_event = main.store.event("timezone-event")
    account = (main.store.get("username"), main.store.get("password_hash"))
    for zone in ["UTC", "America/New_York", "Asia/Kathmandu", "Europe/London", "Etc/GMT+8", "Asia/Shanghai"]:
        response = await client.patch("/api/settings", json={"timezone": zone})
        assert response.status_code == 200, response.text
        assert main.store.get("settings")["timezone"] == zone
        assert (await client.get("/api/settings")).json()["timezone"] == zone
        assert main.store.event("timezone-event") == original_event
        assert (main.store.get("username"), main.store.get("password_hash")) == account
        assert (await client.get("/api/events")).json()[0]["timestamp"] == original_event["timestamp"]
        exported = await client.get("/api/events/export", params={"format": "json"})
        assert exported.json()[0]["timestamp"] == original_event["timestamp"]
        csv_export = await client.get("/api/events/export", params={"format": "csv"})
        assert original_event["timestamp"] in csv_export.text
        from xml.etree import ElementTree as ET
        from aix5_ai.onvif_gateway import TT
        utc_response = ET.fromstring(main.onvif_gateway.device("GetSystemDateAndTime", ""))
        utc = utc_response.find(f".//{{{TT}}}UTCDateTime")
        instant = main.datetime.datetime.now(main.datetime.timezone.utc)
        assert int(utc.findtext(f"{{{TT}}}Date/{{{TT}}}Year")) == instant.year
        assert int(utc.findtext(f"{{{TT}}}Time/{{{TT}}}Hour")) == instant.hour
    for zone in [None, "", "Not/A_Timezone", "../Asia/Shanghai", "/etc/localtime", "UTC+8", "Asia/Shanghai " , "x" * 65]:
        response = await client.patch("/api/settings", json={"timezone": zone})
        assert response.status_code == 422, response.text
        assert main.store.get("settings")["timezone"] == "Asia/Shanghai"
    updated = (await client.get("/api/settings")).json()
    assert updated == original_settings


def insert_query_events(count, *, start=1792857600.0, step=1):
    """Use one transaction for query fixtures; image bytes are irrelevant here."""
    import json
    records = []
    for index in range(count):
        item = {"id": f"query-{index:05}", "camera_id": "query-camera",
                "camera_name": "门口", "created": start + index * step,
                "timestamp": main.datetime.datetime.fromtimestamp(start + index * step, main.datetime.timezone.utc).isoformat(),
                "event_type": "target_detected", "target_type": "person",
                "size": 4, "image_path": str(main.EVENTS / f"query-{index:05}.jpg")}
        records.append((item["id"], item["camera_id"], item["created"], json.dumps(item), item["image_path"], item["size"]))
    with main.store._lock, main.store.db:
        main.store.db.executemany("INSERT INTO detections VALUES (?,?,?,?,?,?)", records)


async def test_event_page_queries_all_rows_and_summary_instead_of_hiding_after_100(client):
    await login(client)
    insert_query_events(620, step=0)
    seen, cursor = [], None
    while True:
        params = {"limit": 73}
        if cursor:
            params["cursor"] = cursor
        response = await client.get("/api/events/page", params=params)
        assert response.status_code == 200, response.text
        page = response.json()
        assert page["total"] == 620
        assert all("/api/events/" in item["screenshot_url"] for item in page["items"])
        seen.extend(item["id"] for item in page["items"])
        cursor = page["next_cursor"]
        if not page["has_more"]:
            assert cursor is None
            break
    assert len(seen) == len(set(seen)) == 620
    assert seen == sorted(seen, reverse=True)
    summary = (await client.get("/api/events/summary")).json()
    assert summary["total"] == 620 and summary["event_bytes"] == 2480
    assert summary["retention_days"] == 7 and summary["max_event_storage_mb"] == 2048


async def test_event_page_offset_jumps_without_walking_every_page(client):
    """The timeline locates a time slot by jumping straight to its page."""
    await login(client)
    insert_query_events(150, step=0)
    everything = (await client.get("/api/events/page", params={"limit": 200})).json()
    assert everything["total"] == 150 and len(everything["items"]) == 150

    jumped = (await client.get("/api/events/page", params={"limit": 60, "offset": 120})).json()
    assert jumped["total"] == 150 and jumped["has_more"] is False and jumped["next_cursor"] is None
    assert [item["id"] for item in jumped["items"]] == [
        item["id"] for item in everything["items"][120:]
    ]
    middle = (await client.get("/api/events/page", params={"limit": 60, "offset": 60})).json()
    assert middle["has_more"] is True and len(middle["items"]) == 60
    beyond = (await client.get("/api/events/page", params={"limit": 60, "offset": 500})).json()
    assert beyond["items"] == [] and beyond["has_more"] is False
    assert (await client.get("/api/events/page", params={"offset": -1})).status_code == 422


async def test_event_local_time_filters_and_timeline_include_entire_day(client):
    await login(client)
    # Oct 30 local midnight (UTC+8), then one event every 5 seconds.
    start = main.datetime.datetime(2026, 10, 29, 16, tzinfo=main.datetime.timezone.utc).timestamp()
    insert_query_events(620, start=start, step=5)
    timeline = (await client.get("/api/events/timeline", params={"date": "2026-10-30"})).json()
    assert timeline["timezone"] == "Asia/Shanghai"
    assert timeline["start"] == start and timeline["end"] - start == 86400
    assert timeline["total"] == 620
    assert sum(bucket["count"] for bucket in timeline["buckets"]) == 620
    assert timeline["buckets"][0]["count"] == 60
    assert timeline["buckets"][10]["count"] == 20
    params = {"start": "2026-10-30T00:05:00", "end": "2026-10-30T00:10:00"}
    page = (await client.get("/api/events/page", params=params)).json()
    assert page["total"] == 60
    assert all(start + 300 <= item["created"] < start + 600 for item in page["items"])
    aware = {"start": "2026-10-29T16:05:00Z", "end": str(start + 600)}
    assert (await client.get("/api/events/page", params=aware)).json() == page
    assert len((await client.get("/api/events", params=params)).json()) == 60
    assert (await client.get("/api/events/timeline", params={"date":"2026-10-30", "camera_id":"other"})).json()["total"] == 0


async def test_event_timeline_uses_calendar_days_across_dst_and_validates_input(client):
    await login(client)
    settings = main.store.get("settings")
    main.store.set("settings", {**settings, "timezone": "America/New_York"})
    for day, hours in [("2026-03-08", 23), ("2026-11-01", 25)]:
        response = await client.get("/api/events/timeline", params={"date":day})
        assert response.status_code == 200
        timeline = response.json()
        assert timeline["end"] - timeline["start"] == hours * 3600
        assert len(timeline["buckets"]) == hours * 12
    for params in [{"start":"bad"}, {"start":"nan"}, {"start":"inf"},
                   {"start":"2026-03-08T02:30:00"},
                   {"start":"2026-10-30T10:00", "end":"2026-10-30T09:00"},
                   {"cursor":"invalid!"}, {"cursor":base64.urlsafe_b64encode(b'[true,"id"]').decode()},
                   {"limit":0}, {"limit":201}]:
        assert (await client.get("/api/events/page", params=params)).status_code == 422
    assert (await client.get("/api/events/timeline", params={"date":"2026-02-30"})).status_code == 422
    assert (await client.get("/api/events/export", params={"format":"xml"})).status_code == 422
    await client.post("/api/auth/logout")
    for path in ["/api/events/page", "/api/events/timeline?date=2026-10-30", "/api/events/summary", "/api/events/export"]:
        assert (await client.get(path)).status_code == 401


async def test_event_exports_are_complete_beyond_5000_and_apply_the_same_range(client):
    import csv
    import io

    await login(client)
    insert_query_events(5105, start=1000000, step=1)
    response = await client.get("/api/events/export", params={"format":"json"})
    assert response.status_code == 200
    items = response.json()
    assert len(items) == len({item["id"] for item in items}) == 5105
    assert items[0]["id"] == "query-05104" and items[-1]["id"] == "query-00000"
    assert "/api/events/query-05104/image?token=" in items[0]["screenshot_url"]
    response = await client.get("/api/events/export", params={"format":"csv"})
    csv_rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert len(csv_rows) == 5105 and csv_rows[0]["camera_name"] == "门口"
    params = {"format":"json", "start":"1000300", "end":"1000400"}
    filtered = (await client.get("/api/events/export", params=params)).json()
    assert len(filtered) == 100
    assert all(1000300 <= item["created"] < 1000400 for item in filtered)


async def test_simultaneous_events_only_annotate_their_own_rule_matches(client, monkeypatch):
    """Each event keeps all its matches, even for a rule with multiple labels."""
    from pathlib import Path
    from aix5_ai.rules import State

    await login(client)
    cid = (await client.post('/api/cameras', json={
        'name': '门口', 'rtsp_url': 'rtsp://localhost'
    })).json()['id']
    await asyncio.sleep(0)
    rules = []
    for config in [
        {'name': '左侧有人', 'target_labels': ['person'], 'confidence_threshold': .8,
         'zone': [[0, 0], [.45, 0], [.45, 1], [0, 1]]},
        {'name': '有猫', 'target_labels': ['cat'], 'confidence_threshold': .5},
        {'name': '右侧没有人', 'target_labels': ['person'], 'confidence_threshold': .8,
         'zone': [[.9, 0], [1, 0], [1, 1], [.9, 1]], 'absence_seconds': 60},
        {'name': '全图有人或猫', 'target_labels': ['person', 'cat'], 'confidence_threshold': .8},
    ]:
        response = await client.post(f'/api/cameras/{cid}/rules', json={**config, 'min_hits': 1})
        assert response.status_code == 200, response.text
        rules.append(response.json())
    main.engine.states[(cid, rules[2]['id'], 'person')] = State(absence_since=time.time()-61)
    detections = [
        {'class_id': 0, 'confidence': .95, 'bbox': [20, 20, 100, 160]},
        {'class_id': 0, 'confidence': .6, 'bbox': [120, 25, 160, 140]},
        {'class_id': 0, 'confidence': .95, 'bbox': [280, 20, 350, 160]},
        {'class_id': 15, 'confidence': .9, 'bbox': [185, 65, 245, 145]},
        {'class_id': 0, 'confidence': .85, 'bbox': [110, 150, 160, 190]},
    ]

    class Detector:
        def infer(self, frame):
            return {'latency_ms': 1, 'detections': detections}

    monkeypatch.setattr(main, 'get_detector', lambda _: Detector())
    frame = np.full((200, 400, 3), 128, np.uint8)
    main.manager.frame_queues[cid].put_nowait((frame, b'unannotated', main.manager.generations[cid]))

    async def wait_events():
        while len(main.store.events()) < 5:
            await asyncio.sleep(.01)

    await asyncio.wait_for(wait_events(), 3)
    events_by_target = {(e['rule_id'], e['target_type']): e for e in main.store.events()}
    assert len(events_by_target) == 5
    expected = [
        (0, 'person', [[20, 20, 100, 160], [110, 150, 160, 190]]),
        (1, 'cat', [[185, 65, 245, 145]]),
        (2, 'person', []),
        (3, 'person', [[20, 20, 100, 160], [280, 20, 350, 160], [110, 150, 160, 190]]),
        (3, 'cat', [[185, 65, 245, 145]]),
    ]
    for index, label, expected_boxes in expected:
        event = events_by_target[(rules[index]['id'], label)]
        decoded = cv2.imdecode(np.frombuffer(Path(event['image_path']).read_bytes(), np.uint8), cv2.IMREAD_COLOR)
        b, g, r = np.moveaxis(decoded.astype(np.int16), -1, 0)
        red = (r > 150) & (r-g > 50) & (r-b > 50)
        assert not red.any(), (event['rule_name'], label)
        assert event['bboxes'] == expected_boxes
        if index == 2:
            assert event['event_type'] == 'target_absent'
    assert np.all(frame == 128)
    # Live metadata keeps every enabled detection; screenshot filtering is local.
    assert len(main.manager.cameras[cid]['detection_payload']['detections']) == 5


async def test_event_title_is_generated_after_persistence_and_returned_in_api(client, monkeypatch):
    from pathlib import Path
    from aix5_ai.vlm import InternVL3EventWorker

    await login(client)
    cid = (await client.post('/api/cameras', json={'name':'测试摄像机','rtsp_url':'rtsp://localhost'})).json()['id']
    rule = await client.post(f'/api/cameras/{cid}/rules', json={
        'name':'有人进入','target_labels':['person'],'min_hits':1,'confidence_threshold':.5})
    assert rule.status_code == 200
    worker = InternVL3EventWorker(main.store); worker.enabled = True
    ready, release = asyncio.Event(), asyncio.Event()
    async def infer(job):
        assert main.store.event(job.event_id)['ai_status']=='processing'
        assert Path(job.image_path).read_bytes()==b'event-frame'
        ready.set()
        await release.wait()
        return '一人在客厅走动'
    monkeypatch.setattr(worker,'_infer',infer)
    monkeypatch.setattr(main,'event_vlm_worker',worker)
    monkeypatch.setattr(main,'get_detector',lambda _: type('Detector',(),{'infer':lambda self,image:{
        'detections':[{'class_id':0,'confidence':.9,'bbox':[2,2,10,14]}]}})())
    monkeypatch.setattr(main,'make_event_snapshot',lambda *_: b'event-frame')
    await worker.start()
    main.manager.frame_queues[cid].put_nowait((np.zeros((16,16,3),np.uint8),None,main.manager.generations[cid]))
    try:
        await asyncio.wait_for(ready.wait(), 3)
        event = main.store.events()[0]
        eid = event['id']
        # The event is readable before generation has completed.
        response = await client.get('/api/events/titles', params={'ids':eid})
        assert response.json()[0]['ai_status']=='processing'
        release.set()
        async def wait_done():
            while main.store.event(eid)['ai_status']!='done':
                await asyncio.sleep(.02)
        await asyncio.wait_for(wait_done(),3)
        title = (await client.get('/api/events/titles',params={'ids':eid})).json()[0]
        assert title['ai_title']=='一人在客厅走动'
        assert 'image_path' not in title
        page = (await client.get('/api/events/page')).json()['items'][0]
        assert page['ai_title']==title['ai_title']
        exported = await client.get('/api/events/export',params={'format':'csv'})
        assert 'ai_title' in exported.text and title['ai_title'] in exported.text
        assert (await client.get('/api/events/titles',params={'ids':','.join(map(str,range(201)))})).status_code==422
        await client.post('/api/auth/logout')
        assert (await client.get('/api/events/titles',params={'ids':eid})).status_code==401
    finally:
        release.set()
        await worker.stop()


async def test_large_model_settings_validate_persist_and_do_not_change_camera_rules(client,monkeypatch):
    from pathlib import Path
    from aix5_ai.schemas import LargeModelConfig
    assert (await client.get('/api/large-model')).status_code==401
    assert (await client.patch('/api/large-model',json={'enabled':False})).status_code==401
    await login(client)
    initial=(await client.get('/api/large-model')).json()
    assert initial['min_interval_seconds']==60 and initial['prompt']==initial['default_prompt']
    prompt='  画面: 客观描述\n只写一行中文，不推测人物身份。  '
    response=await client.patch('/api/large-model',json={'enabled':False,'min_interval_seconds':120,'prompt':prompt})
    assert response.status_code==200
    saved=response.json()
    assert saved['prompt']==prompt.strip() and not saved['enabled']
    assert not main.event_vlm_worker.snapshot()['running']
    for body in ({'prompt':'  '},{'prompt':'x\x00y'},{'min_interval_seconds':-1},
                 {'min_interval_seconds':86401},{'min_interval_seconds':.5},
                 {'min_interval_seconds':True},{'enabled':None},{'prompt':None}):
        assert (await client.patch('/api/large-model',json=body)).status_code==422
    assert (await client.get('/api/large-model')).json()['prompt']==saved['prompt']
    await client.patch('/api/settings',json={'retention_days':3})
    assert (await client.get('/api/settings')).json()['large_model']['min_interval_seconds']==120
    assert (await client.get('/api/settings/export')).json()['settings']['large_model']['prompt']==saved['prompt']
    reopened=Store(main.store.root/'app.db')
    try:assert reopened.get('settings')['large_model']==LargeModelConfig.model_validate(saved).model_dump()
    finally:reopened.close()
    # Runtime options update without changing service/camera processes.
    response=await client.patch('/api/large-model',json={'enabled':True,'min_interval_seconds':0})
    assert response.status_code==200 and response.json()['enabled']
    assert main.event_vlm_worker.min_interval_seconds==0
    assert main.event_vlm_worker.prompt==prompt.strip()
