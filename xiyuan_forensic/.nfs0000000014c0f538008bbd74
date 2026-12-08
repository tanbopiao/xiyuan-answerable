"""洗冤 · 法证可答性 xiyuan-answerable

法证可答性契约标准库：六问勘验（溯源/权限/裁决/完整/重放/反馈），
证据内容寻址登记，缺证据即报 gap，绝不推断。纯 Python 标准库，零依赖。
"""

from .store import Evidence, EvidenceStore
from .case import (
    SIX_QUESTIONS,
    QUESTION_LABELS,
    CaseBinder,
    AnswerabilityReport,
    MANIFEST_VERSION,
)
from .manifest import sign_manifest, verify_manifest

__version__ = "0.1.0"

__all__ = [
    "Evidence",
    "EvidenceStore",
    "SIX_QUESTIONS",
    "QUESTION_LABELS",
    "CaseBinder",
    "AnswerabilityReport",
    "MANIFEST_VERSION",
    "sign_manifest",
    "verify_manifest",
]
