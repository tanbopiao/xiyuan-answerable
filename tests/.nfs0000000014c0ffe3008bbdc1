import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from xiyuan_forensic import (
    SIX_QUESTIONS,
    QUESTION_LABELS,
    AnswerabilityReport,
    CaseBinder,
    EvidenceStore,
    sign_manifest,
    verify_manifest,
)


def make_store():
    store = EvidenceStore()
    e1 = store.register("log", b"event a", {"who": "agent-a"}, "2026-12-08T16:20:00+08:00")
    e2 = store.register("log", b"event b", {"who": "agent-b"}, "2026-12-08T16:21:00+08:00")
    return store, e1, e2


class TestEvidenceStore(unittest.TestCase):
    def test_content_addressed_id(self):
        store, e1, _ = make_store()
        self.assertEqual(len(e1.evidence_id), 64)
        self.assertEqual(e1.kind, "log")

    def test_dedup_same_content(self):
        store, e1, _ = make_store()
        again = store.register("log", b"event a")
        self.assertEqual(again.evidence_id, e1.evidence_id)
        self.assertEqual(len(store), 2)

    def test_str_content_encoded(self):
        store = EvidenceStore()
        ev = store.register("note", "中文证据")
        self.assertEqual(store.content(ev.evidence_id), "中文证据".encode("utf-8"))

    def test_kind_required(self):
        store = EvidenceStore()
        with self.assertRaises(ValueError):
            store.register("", b"x")

    def test_verify_ok(self):
        store, e1, e2 = make_store()
        self.assertTrue(store.verify(e1.evidence_id))
        self.assertTrue(store.verify(e2.evidence_id))

    def test_verify_missing(self):
        store, _, _ = make_store()
        self.assertFalse(store.verify("0" * 64))

    def test_verify_all(self):
        store, e1, e2 = make_store()
        result = store.verify_all()
        self.assertEqual(result, {e1.evidence_id: True, e2.evidence_id: True})

    def test_save_load_roundtrip(self):
        store, e1, e2 = make_store()
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "store.json")
            store.save(path)
            loaded = EvidenceStore.load(path)
            self.assertEqual(len(loaded), 2)
            self.assertIsNotNone(loaded.get(e1.evidence_id))

    def test_load_missing_returns_empty(self):
        loaded = EvidenceStore.load("/nonexistent/path/store.json")
        self.assertEqual(len(loaded), 0)


class TestCaseBinder(unittest.TestCase):
    def setUp(self):
        self.store, self.e1, self.e2 = make_store()
        self.binder = CaseBinder(self.store)

    def test_six_questions_fixed(self):
        self.assertEqual(len(SIX_QUESTIONS), 6)
        self.assertEqual(set(QUESTION_LABELS), set(SIX_QUESTIONS))

    def test_bind_and_report_gap(self):
        self.binder.bind("provenance", self.e1.evidence_id)
        report = self.binder.answerability()
        self.assertFalse(report.answerable)
        self.assertEqual(report.gaps, [q for q in SIX_QUESTIONS if q != "provenance"])
        self.assertEqual(report.verdict, "not-answerable")

    def test_full_answerable(self):
        for q, ev in zip(SIX_QUESTIONS, [self.e1, self.e2, self.e1, self.e2, self.e1, self.e2]):
            self.binder.bind(q, ev.evidence_id)
        report = self.binder.answerability()
        self.assertTrue(report.answerable)
        self.assertEqual(report.gaps, [])

    def test_bind_rejects_unregistered(self):
        with self.assertRaises(KeyError):
            self.binder.bind("provenance", "a" * 64)

    def test_bind_rejects_unknown_question(self):
        with self.assertRaises(ValueError):
            self.binder.bind("seventh", self.e1.evidence_id)

    def test_bind_dedup(self):
        self.binder.bind("provenance", self.e1.evidence_id)
        self.binder.bind("provenance", self.e1.evidence_id)
        self.assertEqual(len(self.binder.bindings("provenance")), 1)

    def test_tampered_evidence_dropped_on_rebind(self):
        self.binder.bind("provenance", self.e1.evidence_id)
        # 模拟篡改：内容被替换导致哈希不合
        self.store._content[self.e1.evidence_id] = b"tampered"
        removed = self.binder.rebind_all()
        self.assertEqual(removed, 1)
        self.assertEqual(self.binder.bindings("provenance"), [])

    def test_report_render_mentions_gap(self):
        report = self.binder.answerability()
        text = report.render()
        self.assertIn("不可答", text)
        self.assertIn("不推断", text)

    def test_report_to_dict(self):
        data = self.binder.answerability().to_dict()
        self.assertEqual(data["verdict"], "not-answerable")
        self.assertEqual(len(data["per_question"]), 6)


class TestManifest(unittest.TestCase):
    def test_sign_and_verify(self):
        manifest = {"case": "c1", "items": [1, 2, 3]}
        signed = sign_manifest(manifest, b"k")
        self.assertTrue(verify_manifest(signed, b"k"))

    def test_tamper_detected(self):
        manifest = {"case": "c1", "items": [1, 2, 3]}
        signed = sign_manifest(manifest, b"k")
        signed["items"] = [9]
        self.assertFalse(verify_manifest(signed, b"k"))

    def test_wrong_key(self):
        manifest = {"case": "c1"}
        signed = sign_manifest(manifest, b"k")
        self.assertFalse(verify_manifest(signed, b"other"))

    def test_unsigned_rejected(self):
        self.assertFalse(verify_manifest({"case": "c1"}, b"k"))

    def test_sign_is_deterministic(self):
        manifest = {"case": "c1", "manifest_version": 1}
        a = sign_manifest(manifest, b"k")
        b = sign_manifest(manifest, b"k")
        self.assertEqual(a["signature"], b["signature"])


if __name__ == "__main__":
    unittest.main()
