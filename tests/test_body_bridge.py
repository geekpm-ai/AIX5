from types import SimpleNamespace

import pytest

from aix5_ai.body_bridge import (
    PerCameraTracker,
    _body_message,
    _decode_packet,
    _encode_packet,
    _scale_result,
)


def roi(kind, x, y, width, height):
    return SimpleNamespace(
        type=kind,
        rect=SimpleNamespace(x_offset=x, y_offset=y, width=width, height=height),
        confidence=0.0,
    )


def test_body_message_keeps_body_parts_keypoints_and_track_id():
    target = SimpleNamespace(
        type="person",
        track_id=42,
        rois=[roi("body", 10, 20, 100, 180), roi("head", 30, 25, 40, 45), roi("face", 35, 30, 24, 28), roi("hand", 80, 100, 18, 20)],
        points=[SimpleNamespace(type="body_kps", point=[SimpleNamespace(x=20, y=30), SimpleNamespace(x=40, y=50)], confidence=[.9, .8])],
    )
    message = SimpleNamespace(header=SimpleNamespace(frame_id="7"), targets=[target])
    result = _body_message(message)
    assert result["frame_id"] == "7"
    assert [item["label"] for item in result["detections"]] == ["body", "head", "face", "hand"]
    assert all(item["track_id"] == 42 for item in result["detections"])
    assert len(result["detections"][0]["keypoints"]) == 2
    assert result["detections"][1]["keypoints"] == []


def test_packet_keeps_camera_identity_and_sequence():
    packet = _encode_packet("camera-a", 17, b"jpeg")
    assert _decode_packet(packet) == ("camera-a", 17, 0, b"jpeg")


def test_packet_supports_raw_bgr_frames():
    packet = _encode_packet("camera-a", 17, b"bgr", encoding=1)
    assert _decode_packet(packet) == ("camera-a", 17, 1, b"bgr")


def test_tracker_state_is_independent_per_bridge_camera():
    tracker_a = PerCameraTracker()
    tracker_b = PerCameraTracker()
    body = lambda x: {"label": "body", "bbox": [x, 10, x + 100, 190], "track_id": 999}
    part = lambda x: {"label": "face", "bbox": [x + 20, 30, x + 60, 70], "track_id": 999}

    first_a = tracker_a.assign([body(10), part(10)])
    second_a = tracker_a.assign([body(12), part(12)])
    first_b = tracker_b.assign([body(10), part(10)])

    assert [item["track_id"] for item in first_a] == [1, 1]
    assert [item["track_id"] for item in second_a] == [1, 1]
    assert [item["track_id"] for item in first_b] == [1, 1]


def test_tracker_keeps_id_when_rectangle_jitters_below_iou_threshold():
    tracker = PerCameraTracker()
    first = tracker.assign(
        [{"label": "body", "bbox": [100, 100, 300, 500], "track_id": 0}]
    )
    # The tighter detector rectangle has IoU < 0.30 with the first one, but
    # its center is unchanged and it is clearly the same person.
    second = tracker.assign(
        [{"label": "body", "bbox": [150, 200, 250, 400], "track_id": 0}]
    )
    assert first[0]["track_id"] == second[0]["track_id"] == 1


def test_tracker_keeps_id_after_short_detection_gap():
    tracker = PerCameraTracker()
    tracker.assign([{"label": "body", "bbox": [100, 100, 300, 500], "track_id": 0}])
    tracker.assign([])
    resumed = tracker.assign(
        [{"label": "body", "bbox": [104, 102, 304, 502], "track_id": 0}]
    )
    assert resumed[0]["track_id"] == 1


def test_scale_result_restores_original_camera_coordinates():
    result = {
        "detections": [
            {
                "label": "body",
                "bbox": [10, 20, 110, 220],
                "keypoints": [{"x": 30, "y": 40, "score": 0.9}],
            }
        ]
    }
    _scale_result(result, 1920, 1080, 960, 544)
    assert result["detections"][0]["bbox"] == pytest.approx([20, 39.705882352941174, 220, 436.7647058823529])
    assert result["detections"][0]["keypoints"][0]["x"] == pytest.approx(60)
    assert result["detections"][0]["keypoints"][0]["y"] == pytest.approx(79.41176470588235)


async def test_result_disconnect_and_detector_exit_are_unhealthy():
    import asyncio
    from aix5_ai.body_bridge import BodyInferenceBridge
    bridge=BodyInferenceBridge('shared')
    bridge.process=SimpleNamespace(returncode=None,pid=1)
    bridge.detector=SimpleNamespace(returncode=None,pid=2)
    bridge.writer=SimpleNamespace(is_closing=lambda:False)
    bridge.reader=asyncio.StreamReader()
    waiter=asyncio.get_running_loop().create_future()
    bridge._waiters['camera-a:1']=waiter
    bridge._reader_task=asyncio.create_task(bridge._read_results())
    assert bridge.is_alive()
    bridge.detector.returncode=1
    assert not bridge.is_alive()
    bridge.detector.returncode=None
    bridge.reader.feed_eof()
    with pytest.raises(RuntimeError,match='结果通道'):
        await waiter
    await bridge._reader_task
    assert not bridge.is_alive()


async def test_timeout_only_restarts_pair_when_all_result_flow_stopped():
    import asyncio
    from aix5_ai.body_bridge import BodyInferenceBridge
    bridge=BodyInferenceBridge('shared')
    # Camera A loses one sample, while B still returns fresh results.
    bridge._last_result_at=115
    bridge._request_timed_out('camera-a:1',110)
    assert bridge._failure_reason is None
    other=asyncio.get_running_loop().create_future()
    bridge._waiters['camera-b:3']=other
    bridge._last_result_at=105
    bridge._request_timed_out('camera-a:2',110)
    with pytest.raises(RuntimeError,match='结果流中断'):
        await other
    assert bridge._failure_reason


async def test_empty_detection_is_healthy_but_capture_error_is_not_an_absence():
    import asyncio,json,struct
    from aix5_ai.body_bridge import BodyInferenceBridge
    bridge=BodyInferenceBridge('shared');bridge.reader=asyncio.StreamReader()
    loop=asyncio.get_running_loop()
    first=loop.create_future();second=loop.create_future()
    bridge._waiters={'camera-a:1':first,'camera-b:1':second}
    task=asyncio.create_task(bridge._read_results())
    for response in ({'frame_id':'camera-a:1','detections':[]},
                     {'frame_id':'camera-b:1','error':'capture unavailable'}):
        data=json.dumps(response).encode();bridge.reader.feed_data(struct.pack('!I',len(data))+data)
    assert (await first)['detections']==[]
    with pytest.raises(RuntimeError,match='capture unavailable'):
        await second
    assert bridge.results_received==1 and bridge._last_result_at is not None
    task.cancel();await asyncio.gather(task,return_exceptions=True)


async def test_close_reaps_both_owned_processes():
    import asyncio,os,sys
    from aix5_ai.body_bridge import BodyInferenceBridge
    bridge=BodyInferenceBridge('shared')
    for name in ('process','detector'):
        child=await asyncio.create_subprocess_exec(sys.executable,'-c','import time; time.sleep(60)',start_new_session=True)
        setattr(bridge,name,child)
    children=[bridge.process,bridge.detector]
    await asyncio.wait_for(bridge.close(),5)
    assert all(child.returncode is not None for child in children)
    assert bridge.process is bridge.detector is None
    assert not bridge.is_alive()


async def test_four_channels_recover_through_one_shared_detector(monkeypatch):
    import asyncio
    from aix5_ai import main
    created=[]
    class Bridge:
        def __init__(self,*_):
            created.append(self);self._trackers={};self.alive=False
        def is_alive(self):return self.alive
        def snapshot(self):return {'alive':self.alive}
        async def close(self):self.alive=False;self._trackers.clear()
        async def start(self):await asyncio.sleep(0);self.alive=True
    old=Bridge();old._trackers={'camera-a':object()};tracker=old._trackers['camera-a'];created.clear()
    ids=['camera-a','camera-b','camera-c','camera-d']
    monkeypatch.setattr(main,'BodyInferenceBridge',Bridge)
    monkeypatch.setattr(main,'manager',SimpleNamespace(cameras={cid:{'model_id':'body','enabled':True} for cid in ids}))
    monkeypatch.setattr(main,'body_bridge_lock',asyncio.Lock())
    monkeypatch.setattr(main,'body_bridges',{'_shared':old,**{cid:old for cid in ids}})
    monkeypatch.setattr(main,'body_bridge_restarts',0)
    await asyncio.gather(*(main.ensure_body_bridge(cid) for cid in ids))
    assert len(created)==1 and main.body_bridge_restarts==1
    assert all(main.body_bridges[cid] is created[0] for cid in ids)
    assert created[0]._trackers['camera-a'] is tracker


async def test_native_sample_loss_retries_latest_frame_with_new_identity(monkeypatch):
    import asyncio,json,struct,numpy as np
    from aix5_ai import body_bridge as module
    bridge=module.BodyInferenceBridge('shared');bridge.reader=asyncio.StreamReader()
    bridge.process=SimpleNamespace(returncode=None);bridge.detector=SimpleNamespace(returncode=None)
    bridge._reader_task=asyncio.create_task(bridge._read_results())
    sent=[];loop=asyncio.get_running_loop()
    def deliver(sequence):
        data=json.dumps({'frame_id':f'camera-a:{sequence}','detections':[]}).encode()
        bridge.reader.feed_data(struct.pack('!I',len(data))+data)
    class Writer:
        def is_closing(self):return False
        def write(self,wire):
            source,seq,encoding,payload=module._decode_packet(wire[4:]);sent.append((source,seq,encoding,payload))
            if seq==2:
                # A delayed response for the lost request must never satisfy
                # the fresh request, even though the camera is the same.
                deliver(1);deliver(2)
        async def drain(self):pass
    bridge.writer=Writer()
    monkeypatch.setattr(module,'BODY_SAMPLE_TIMEOUT',.01)
    monkeypatch.setattr(module,'BODY_RESULT_TIMEOUT',.2)
    try:
        result=await bridge.infer_nv12(np.zeros((24,16),np.uint8),'camera-a',9)
        assert result['frame_id']=='camera-a:2'
        assert [x[1] for x in sent]==[1,2]
        assert all(x[2]==4 for x in sent)
        assert bridge.sample_retries==1 and bridge._failure_reason is None
        assert not bridge._waiters
    finally:
        bridge._reader_task.cancel();await asyncio.gather(bridge._reader_task,return_exceptions=True)


async def test_fresh_frame_retries_still_detect_a_stalled_pipeline(monkeypatch):
    import asyncio,time,numpy as np
    from aix5_ai import body_bridge as module
    bridge=module.BodyInferenceBridge('shared')
    bridge.process=SimpleNamespace(returncode=None);bridge.detector=SimpleNamespace(returncode=None)
    bridge._reader_task=asyncio.get_running_loop().create_future()
    bridge._last_result_at=time.monotonic()-1
    class Writer:
        def is_closing(self):return False
        def write(self,data):pass
        async def drain(self):pass
    bridge.writer=Writer()
    monkeypatch.setattr(module,'BODY_SAMPLE_TIMEOUT',.01)
    monkeypatch.setattr(module,'BODY_RESULT_TIMEOUT',.05)
    with pytest.raises(TimeoutError,match='推理超时'):
        await bridge.infer_nv12(np.zeros((24,16),np.uint8),'camera-a',9)
    assert not bridge.is_alive() and bridge.sample_retries>=2 and not bridge._waiters
    bridge._reader_task.cancel()
