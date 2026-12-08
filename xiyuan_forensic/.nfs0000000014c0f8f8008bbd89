"""六问勘验：法证可答性契约与裁决报告。

洗冤之道：据证定谳，疑者不臆断。六问之中任何一问缺证据，
即报「不可答」（gap），绝不以推断补足——fail-closed。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .store import EvidenceStore

#: 六问：法证可答性契约的固定勘验条目
SIX_QUESTIONS = (
    "provenance",    # 一问溯源：源到汇，每一步经手可查
    "permission",    # 二问权限：谁在何权限下动了它
    "adjudication",  # 三问裁决：每次放行或拒绝有裁决记录
    "integrity",     # 四问完整：记录未被篡改，哈希可复算
    "replay",        # 五问重放：凭记录可重放还原过程
    "feedback",      # 六问反馈：事后有整改回执，不贰过
)

QUESTION_LABELS = {
    "provenance": "源到汇溯源",
    "permission": "权限路径",
    "adjudication": "策略裁决",
    "integrity": "记录完整性",
    "replay": "重放充分性",
    "feedback": "防复发反馈",
}

MANIFEST_VERSION = 1


class CaseBinder:
    """案件勘验Binder：把证据绑定到六问，按问裁决可答性。"""

    def __init__(self, store: EvidenceStore) -> None:
        self._store = store
        self._bindings: Dict[str, List[str]] = {q: [] for q in SIX_QUESTIONS}

    def bind(self, question: str, evidence_id: str) -> None:
        """绑定证据到某问。证据不在册或验明不过，拒绝绑定。"""
        if question not in SIX_QUESTIONS:
            raise ValueError(f"未知勘验条目：{question}（六问之外不勘）")
        if self._store.get(evidence_id) is None:
            raise KeyError(f"证据不在册：{evidence_id[:12]}…（不在册者不绑）")
        if not self._store.verify(evidence_id):
            raise ValueError(f"证据验明不过：{evidence_id[:12]}…（存疑者不绑）")
        if evidence_id not in self._bindings[question]:
            self._bindings[question].append(evidence_id)

    def bindings(self, question: str) -> List[str]:
        return list(self._bindings[question])

    def answerability(self) -> "AnswerabilityReport":
        """六问勘验：逐问裁决，缺证据即报 gap，不推断。"""
        per_question: Dict[str, Dict[str, Any]] = {}
        gaps: List[str] = []
        for q in SIX_QUESTIONS:
            bound = self._bindings[q]
            valid = [eid for eid in bound if self._store.verify(eid)]
            if valid:
                per_question[q] = {
                    "status": "answered",
                    "label": QUESTION_LABELS[q],
                    "evidence": valid,
                }
            else:
                per_question[q] = {
                    "status": "gap",
                    "label": QUESTION_LABELS[q],
                    "evidence": [],
                }
                gaps.append(q)
        return AnswerabilityReport(
            answerable=(not gaps),
            per_question=per_question,
            gaps=gaps,
        )

    def rebind_all(self) -> int:
        """全案复验：哈希不过的绑定自动解绑，返回解绑数。"""
        removed = 0
        for q in SIX_QUESTIONS:
            kept = []
            for eid in self._bindings[q]:
                if self._store.verify(eid):
                    kept.append(eid)
                else:
                    removed += 1
            self._bindings[q] = kept
        return removed


@dataclass
class AnswerabilityReport:
    """勘验裁决报告：可答与否，缺在何问，逐问清册。"""

    answerable: bool
    per_question: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    gaps: List[str] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        return "answerable" if self.answerable else "not-answerable"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "verdict": self.verdict,
            "answerable": self.answerable,
            "gaps": [QUESTION_LABELS[g] for g in self.gaps],
            "per_question": self.per_question,
        }

    def render(self) -> str:
        lines = [f"勘验裁决：{'可答' if self.answerable else '不可答（fail-closed）'}"]
        for q in SIX_QUESTIONS:
            item = self.per_question[q]
            mark = "√" if item["status"] == "answered" else "×"
            lines.append(f"  {mark} {item['label']}", )
            if item["status"] == "gap":
                lines[-1] += "　缺证据——报 gap，不推断"
        if self.gaps:
            lines.append(f"缺口：{len(self.gaps)} 问缺证，据证定谳，疑者不臆断")
        return "\n".join(lines)
