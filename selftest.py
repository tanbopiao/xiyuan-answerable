#!/usr/bin/env python3
"""洗冤 · 法证可答性 自检：十项快检，全绿方可出仓。"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from xiyuan_forensic import (
    SIX_QUESTIONS,
    CaseBinder,
    EvidenceStore,
    sign_manifest,
    verify_manifest,
)

CHECKS = []


def check(name):
    def deco(fn):
        CHECKS.append((name, fn))
        return fn
    return deco


def make_fixtures():
    """构造：四件证据 + 绑定前四问的案件。"""
    store = EvidenceStore()
    log = store.register("log", b"step1 -> step2 -> sink", {"who": "agent-a"}, "2026-12-08T16:20:00+08:00")
    perm = store.register("approval", b"allow: deploy by policy-7", {"role": "operator"})
    adj = store.register("verdict", b"adjudication: approve #1024")
    replay = store.register("trace", b"replay events e1..e9")
    binder = CaseBinder(store)
    for q, ev in zip(SIX_QUESTIONS[:4], [log, perm, adj, replay]):
        binder.bind(q, ev.evidence_id)
    return store, binder


@check("1 证据入册即内容寻址")
def t01():
    store, _ = make_fixtures()
    ev = store.get(store.register("log", b"abc").evidence_id)
    assert ev.evidence_id is not None and len(ev.evidence_id) == 64


@check("2 同内容不重复立册")
def t02():
    store, _ = make_fixtures()
    a = store.register("log", b"same")
    b = store.register("log", b"same")
    assert a.evidence_id == b.evidence_id and len(store) == len(make_fixtures()[0]) + 1


@check("3 验明正身：在册且哈希合")
def t03():
    store, _ = make_fixtures()
    eids = list(store._evidence)
    assert all(store.verify(e) for e in eids)


@check("4 不在册者不可答")
def t04():
    store, _ = make_fixtures()
    assert store.verify("deadbeef" * 8) is False


@check("5 六问契约固定：勘验条目不可增删")
def t05():
    assert SIX_QUESTIONS == (
        "provenance", "permission", "adjudication",
        "integrity", "replay", "feedback",
    )


@check("6 缺证据即报 gap（fail-closed）")
def t06():
    store, binder = make_fixtures()
    report = binder.answerability()
    assert report.answerable is False
    assert set(report.gaps) == {"replay", "feedback"} or set(report.gaps) == {"feedback", "replay"}


@check("7 六问全绑定方可答")
def t07():
    store, binder = make_fixtures()
    fb = store.register("receipt", b"fixed: patch applied, drill passed")
    binder.bind("feedback", fb.evidence_id)
    rp = store.register("replay2", b"full event replay")
    binder.bind("replay", rp.evidence_id)
    assert binder.answerability().answerable is True


@check("8 绑定不在册证据被拒")
def t08():
    store, binder = make_fixtures()
    try:
        binder.bind("provenance", "f" * 64)
        raise AssertionError("应当拒绝")
    except KeyError:
        pass


@check("9 六问之外不勘")
def t09():
    store, binder = make_fixtures()
    try:
        binder.bind("seventh", store.get(list(store._evidence)[0]).evidence_id)
        raise AssertionError("应当拒绝")
    except ValueError:
        pass


@check("10 签押清单：签在则卷在，改一字即验押不过")
def t10():
    manifest = {"case": "demo", "findings": ["a", "b"], "manifest_version": 1}
    signed = sign_manifest(manifest, b"key")
    assert verify_manifest(signed, b"key") is True
    tampered = dict(signed)
    tampered["findings"] = ["a", "c"]
    assert verify_manifest(tampered, b"key") is False


def main() -> int:
    ok = 0
    for name, fn in CHECKS:
        try:
            fn()
            print(f"  √ {name}")
            ok += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  × {name}: {exc}")
    total = len(CHECKS)
    print(f"自检 {ok}/{total} " + ("全绿" if ok == total else "有红"))
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
