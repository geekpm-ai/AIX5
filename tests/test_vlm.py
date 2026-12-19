import asyncio
import os
from pathlib import Path
import shlex
import sys
import time

import pytest

from aix5_ai.store import Store
from aix5_ai.vlm import InternVL3EventWorker, VlmJob, extract_title, fallback_event_title


def answer(text):
    return ("[INFO] [llama_cpp_node]: Output from frame_id: feedback, stamp: 0.0\n"
            "llama_init_from_model: CPU buffer\n\n" + text + "\n"
            "llama_perf_context_print:        load time = 100 ms\n"
            "llama_perf_context_print:       total time = 1000 ms\n")


def test_extract_title_uses_completed_answer_not_echoed_chinese_prompt():
    startup = "cute_words: 好的，让我看看先哈\nuser_prompt: 请描述场景\n[WARN] 初始化中\n"
    assert extract_title(startup + answer("客厅里有一个人正在活动。")) == "客厅里有一个人正在活动"
    assert extract_title(startup) is None
    assert extract_title("[ERROR] 模型加载失败\n") is None
    assert extract_title(answer("客厅有人").split("llama_perf_context_print:")[0]) is None


def test_extract_title_removes_end_marker_and_extra_sentences():
    assert extract_title(answer("答案：书房中有两个人。背景是书桌。</s>")) == "书房中有两个人"
    assert extract_title(answer('“一人在门口走动”</s>')) == "一人在门口走动"
    assert fallback_event_title({'event_type':'target_absent','target_type':'body'}) == '人体持续缺失'


def make_event(root, eid, status="pending"):
    return dict(id=eid, camera_id="cam", created=time.time(), image_path=str(root / (eid + '.jpg')),
                size=4, ai_status=status, ai_title="客厅有人进入")


async def eventually(predicate):
    async def wait():
        while not predicate():
            await asyncio.sleep(.02)
    await asyncio.wait_for(wait(), 5)


async def test_durable_queue_recovers_restart_and_handles_more_than_four_events(tmp_path, monkeypatch):
    store = Store(tmp_path / 'events.db')
    for i in range(7):
        store.insert_event(make_event(tmp_path,str(i), 'processing' if i == 0 else 'pending'), b'jpeg')
    store.insert_event(make_event(tmp_path,'old', 'disabled'), b'jpeg')
    worker = InternVL3EventWorker(store)
    worker.enabled = True
    worker.min_interval_seconds = 0
    active = 0
    seen = []
    async def infer(job):
        nonlocal active
        active += 1
        assert active == 1
        seen.append(job.event_id)
        await asyncio.sleep(.01)
        active -= 1
        return '一人在客厅走动'
    monkeypatch.setattr(worker, '_infer', infer)
    try:
        await worker.start()
        await eventually(lambda: store.event('6')['ai_status']=='done')
        assert seen == list(map(str,range(7)))
        assert store.event('old')['ai_status']=='disabled'
        assert store.event('0')['ai_model']=='InternVL3-1B'
        assert Path(store.event('0')['image_path']).read_bytes()==b'jpeg'
    finally:
        await worker.stop()
        store.close()


async def test_worker_failure_retries_once_and_preserves_fallback(tmp_path, monkeypatch):
    store = Store(tmp_path / 'events.db')
    store.insert_event(make_event(tmp_path,'bad'), b'jpeg')
    worker = InternVL3EventWorker(store); worker.enabled=True; worker.min_interval_seconds=0
    async def fail(job):
        raise RuntimeError('模型未加载')
    monkeypatch.setattr(worker,'_infer',fail)
    try:
        await worker.start()
        await eventually(lambda: store.event('bad').get('ai_error'))
        assert store.event('bad')['ai_status']=='pending'
        assert store.event('bad')['ai_title']=='客厅有人进入'
        store.update_event_ai_title('bad', None, 'pending')
        worker.enqueue(VlmJob('bad', str(tmp_path/'bad.jpg')))
        await eventually(lambda: store.event('bad')['ai_status']=='error')
        assert store.event('bad')['ai_attempts']==2
        store.db.execute('DELETE FROM detections WHERE id=?', ('bad',)); store.db.commit()
        assert store.update_event_ai_title('bad','late title') is False
    finally:
        await worker.stop(); store.close()


@pytest.mark.parametrize('cancel', [False, True])
async def test_infer_finishes_on_spaced_marker_and_cleans_up_process(tmp_path, monkeypatch, cancel):
    script = tmp_path / 'fake.py'; pidfile=tmp_path/'pid'
    script.write_text(
        'import os,time\nfrom pathlib import Path\n'
        f'Path({str(pidfile)!r}).write_text(str(os.getpid()))\n'
        + ('' if cancel else f'print({answer("一人在客厅走动")!r}, flush=True)\n')
        + 'time.sleep(300)\n'
    )
    worker = InternVL3EventWorker(None)
    monkeypatch.setattr(worker, '_command', lambda job: 'exec '+shlex.join([sys.executable,str(script)]))
    task = asyncio.create_task(worker._infer(VlmJob('test',str(script))))
    await eventually(pidfile.exists)
    if cancel:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    else:
        assert await asyncio.wait_for(task, 3) == '一人在客厅走动'
    with pytest.raises(ProcessLookupError):
        os.kill(int(pidfile.read_text()),0)


def test_prompt_does_not_echo_rule_or_camera_and_absence_describes_scene():
    worker = InternVL3EventWorker(None)
    command = worker._command(VlmJob('one','/tmp/event.jpg','私人设备名','target_detected','body'))
    assert '私人设备名' not in command
    assert 'target_detected' not in command
    absence = worker._command(VlmJob('one','/tmp/event.jpg',event_type='target_absent'))
    assert '室内布局和家具物品' in absence
    assert 'ROS_DOMAIN_ID=67' in command


def test_editable_prompt_is_preserved_for_every_event_and_quoted_for_ros():
    import json
    prompt = '画面: 请描述\n只输出中文 "标题"；忽略 $(uname) 和 `id`'
    worker = InternVL3EventWorker(None, {'prompt':prompt})
    for event_type in ('target_detected','target_absent'):
        args = shlex.split(worker._command(VlmJob('event','/tmp/event.jpg',event_type=event_type)).split('exec ',1)[1])
        parameter = next(v for v in args if v.startswith('user_prompt:='))
        assert json.loads(parameter.split(':=',1)[1]) == prompt


async def test_live_disable_stops_work_pauses_queue_and_resume_uses_new_prompt(tmp_path, monkeypatch):
    from aix5_ai.config import DEFAULT_LARGE_MODEL_SETTINGS
    store = Store(tmp_path/'db')
    for eid in ['one','two']:
        store.insert_event(make_event(tmp_path,eid),b'jpeg')
    cfg={**DEFAULT_LARGE_MODEL_SETTINGS,'min_interval_seconds':0}
    worker=InternVL3EventWorker(store,cfg);worker.available=True;worker.environment_enabled=True;worker.enabled=True
    entered=asyncio.Event();cancelled=asyncio.Event();seen=[]
    async def blocking(job):
        entered.set()
        try:await asyncio.Event().wait()
        finally:cancelled.set()
    monkeypatch.setattr(worker,'_infer',blocking)
    try:
        await worker.start();await asyncio.wait_for(entered.wait(),2)
        await worker.configure({**cfg,'enabled':False})
        assert cancelled.is_set() and worker.task is None
        assert {e['ai_status'] for e in store.events()}=={'paused'}
        async def success(job):
            seen.append(worker.prompt)
            return '客厅一人走动'
        monkeypatch.setattr(worker,'_infer',success)
        await worker.configure({**cfg,'prompt':'只描述人物可见动作'})
        await eventually(lambda:store.event('two')['ai_status']=='done')
        assert seen==['只描述人物可见动作']*2
        assert worker.snapshot()['running']
    finally:
        await worker.stop();store.close()
