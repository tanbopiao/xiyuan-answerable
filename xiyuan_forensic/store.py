"""证据库：内容寻址登记与完整性校验。

洗冤之道：检验得实。每一件证据入册时即以内容哈希立此存照，
此后任何读取都可重算哈希验明正身——记录被篡改则校验不过。
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


def _content_hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


@dataclass
class Evidence:
    """一件入册证据：内容寻址，元数据随册。"""

    evidence_id: str          # sha256(content)，内容寻址
    kind: str                 # 证据类别，如 "log" / "approval" / "diff" / "receipt"
    meta: Dict[str, Any]      # 结构化元数据（谁、何时、何权限等，由调用方如实填写）
    registered_at: str        # 入册时刻（ISO-8601 字符串，由调用方时钟提供）

    def to_dict(self) -> Dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "kind": self.kind,
            "meta": self.meta,
            "registered_at": self.registered_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Evidence":
        return cls(
            evidence_id=data["evidence_id"],
            kind=data["kind"],
            meta=dict(data.get("meta", {})),
            registered_at=data["registered_at"],
        )


class EvidenceStore:
    """证据库：登记、验明、按册取阅。

    纪律：登记即存照（内容哈希），验明即重算（不信任缓存）。
    """

    def __init__(self) -> None:
        self._evidence: Dict[str, Evidence] = {}
        self._content: Dict[str, bytes] = {}

    def register(
        self,
        kind: str,
        content: bytes = b"",
        meta: Optional[Dict[str, Any]] = None,
        registered_at: str = "",
    ) -> Evidence:
        """证据入册：以内容哈希为凭，重复内容不重复立册。"""
        if not kind:
            raise ValueError("证据须有类别（kind）")
        if isinstance(content, str):
            content = content.encode("utf-8")
        eid = _content_hash(content)
        if eid in self._evidence:
            return self._evidence[eid]
        ev = Evidence(
            evidence_id=eid,
            kind=kind,
            meta=dict(meta or {}),
            registered_at=registered_at,
        )
        self._evidence[eid] = ev
        self._content[eid] = content
        return ev

    def get(self, evidence_id: str) -> Optional[Evidence]:
        return self._evidence.get(evidence_id)

    def content(self, evidence_id: str) -> Optional[bytes]:
        return self._content.get(evidence_id)

    def verify(self, evidence_id: str) -> bool:
        """验明正身：重算内容哈希与册载 ID 比对。证据不在册即不可答。"""
        ev = self._evidence.get(evidence_id)
        if ev is None:
            return False
        return _content_hash(self._content.get(evidence_id, b"")) == ev.evidence_id

    def verify_all(self) -> Dict[str, bool]:
        return {eid: self.verify(eid) for eid in self._evidence}

    def __len__(self) -> int:
        return len(self._evidence)

    # ---- 落盘（原子写） ----

    def save(self, path: str) -> None:
        records = [ev.to_dict() for ev in self._evidence.values()]
        payload = json.dumps(records, ensure_ascii=False, indent=2)
        dir_ = os.path.dirname(os.path.abspath(path))
        fd, tmp = tempfile.mkstemp(dir=dir_, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    @classmethod
    def load(cls, path: str) -> "EvidenceStore":
        store = cls()
        if not os.path.exists(path):
            return store
        with open(path, "r", encoding="utf-8") as f:
            records = json.load(f)
        for rec in records:
            ev = Evidence.from_dict(rec)
            store._evidence[ev.evidence_id] = ev
            store._content[ev.evidence_id] = b""  # 落盘只存册页，不存原件
        return store
