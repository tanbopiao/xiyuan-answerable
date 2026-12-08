"""签押清单：案件清册的签押与验押。

洗冤之道：检验文书须签押负责。清单以 HMAC-SHA256 签押，
验押不过即视为被篡改——签在则卷在，签失则卷疑。
"""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any, Dict

from .case import MANIFEST_VERSION


def _canonical(manifest: Dict[str, Any]) -> bytes:
    payload = {k: v for k, v in manifest.items() if k != "signature"}
    return json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")


def sign_manifest(manifest: Dict[str, Any], key: bytes) -> Dict[str, Any]:
    """签押：对清单正文（除 signature 外全部字段）作 HMAC-SHA256。"""
    body = dict(manifest)
    body.setdefault("manifest_version", MANIFEST_VERSION)
    digest = hmac.new(key, _canonical(body), hashlib.sha256).hexdigest()
    signed = dict(body)
    signed["signature"] = digest
    return signed


def verify_manifest(signed: Dict[str, Any], key: bytes) -> bool:
    """验押：重算签押比对。清单不在册结构或缺签押即不可信。"""
    if "signature" not in signed:
        return False
    expected = sign_manifest(signed, key)["signature"]
    return hmac.compare_digest(expected, signed["signature"])
