"""洗冤 · 法证可答性 MCP 服务

把六问勘验契约暴露为 MCP 工具：证据登记（内容寻址）、验明正身、
绑定六问、勘验裁决、清册签押验押。会话内维护一册证据与一案绑定。
"""

from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from xiyuan_forensic import (
    SIX_QUESTIONS,
    QUESTION_LABELS,
    CaseBinder,
    EvidenceStore,
    sign_manifest,
    verify_manifest,
)

mcp = FastMCP("xiyuan-answerable")

_store = EvidenceStore()
_binder = CaseBinder(_store)


def _dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


@mcp.tool()
def register_evidence(kind: str, payload: str, meta: str = "{}") -> str:
    """登记一条证据：内容寻址（SHA-256），同内容去重。meta 为 JSON 对象（谁/何时/何源）。"""
    try:
        meta_obj = json.loads(meta) if meta else {}
    except json.JSONDecodeError as exc:
        return _dump({"error": f"meta 不是合法 JSON: {exc}"})
    ev = _store.register(kind, payload.encode("utf-8"), meta_obj)
    return _dump({"evidence_id": ev.evidence_id, "kind": ev.kind, "meta": ev.meta})


@mcp.tool()
def verify_evidence(evidence_id: str) -> str:
    """验明正身：重算内容哈希与登记值比对，不信任缓存。"""
    if _store.get(evidence_id) is None:
        return _dump({"error": "证据不在册", "evidence_id": evidence_id})
    return _dump({"evidence_id": evidence_id, "verified": _store.verify(evidence_id)})


@mcp.tool()
def bind_evidence(question: str, evidence_id: str) -> str:
    """把证据绑定到六问之一（provenance/permission/adjudication/integrity/replay/feedback）。不在册者不绑。"""
    if question not in SIX_QUESTIONS:
        return _dump({
            "error": "六问之外不勘",
            "valid_questions": {q: QUESTION_LABELS[q] for q in SIX_QUESTIONS},
        })
    if _store.get(evidence_id) is None:
        return _dump({"error": "证据不在册，不绑", "evidence_id": evidence_id})
    _binder.bind(question, evidence_id)
    return _dump({"bound": {question: evidence_id}})


@mcp.tool()
def answerability() -> str:
    """出勘验裁决清册：逐问 √/×，缺证报 gap 不推断；六问全答方为可答。"""
    report = _binder.answerability()
    return _dump(report.to_dict())


@mcp.tool()
def rebind_all() -> str:
    """全案复验：自动解绑已被篡改的绑定，返回解绑数量。"""
    return _dump({"unbound_tampered": _binder.rebind_all()})


@mcp.tool()
def sign_case_manifest(key_hex: str) -> str:
    """对当前案件清册做 HMAC-SHA256 签押。key_hex 为 32 字节十六进制密钥。"""
    try:
        key = bytes.fromhex(key_hex)
    except ValueError:
        return _dump({"error": "key_hex 不是合法十六进制"})
    manifest = {
        "bindings": {q: _binder.bindings(q) for q in SIX_QUESTIONS},
        "evidence": [
            _store.get(eid).to_dict() for eid in sorted(_store.verify_all())
        ],
    }
    return _dump(sign_manifest(manifest, key))


@mcp.tool()
def verify_case_manifest(signed_json: str, key_hex: str) -> str:
    """验押：清册改一字即验押不过。signed_json 为 sign_case_manifest 的返回，key_hex 同签押时。"""
    try:
        key = bytes.fromhex(key_hex)
        signed = json.loads(signed_json)
    except (ValueError, json.JSONDecodeError) as exc:
        return _dump({"error": f"输入不合法: {exc}"})
    return _dump({"verified": verify_manifest(signed, key)})


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
