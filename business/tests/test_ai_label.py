"""AI 표시 판정 시험. python -m unittest discover -s business/tests -t ."""
import os, sys, tempfile, unittest
from unittest import mock
from scripts import ai_label as A

F = lambda **k: {**dict.fromkeys(A.FACTS, False), **k}


class Brief(unittest.TestCase):
    """기획서 8번의 여섯 가지"""
    def v(self, **k):
        r = A.judge(F(**k)); return r["verdict"], r["recommend"]
    def test1_script_only(self): self.assertEqual(self.v(ai_script=True, ai_voice=True), (A.NO, "OFF"))
    def test2_illustrated_court(self): self.assertEqual(self.v(ai_image=True, real_case=True), (A.NO, "OFF"))
    def test3_real_party(self): self.assertEqual(self.v(ai_video=True, realistic=True, real_person=True, real_case=True), (A.YES, "ON"))
    def test4_fake_scene(self): self.assertEqual(self.v(ai_video=True, realistic=True, fictional_event=True), (A.YES, "ON"))
    def test5_fake_speech(self): self.assertEqual(self.v(ai_voice=True, voice_of_real_person=True), (A.YES, "ON"))
    def test6_fictional_people(self): self.assertEqual(self.v(ai_video=True, realistic=True, real_case=True), (A.ASK, "ON"))


class More(unittest.TestCase):
    def test_unknown_is_never_no(self):
        for k in A.RISKY:
            self.assertEqual(A.judge(F(ai_image=True, ai_voice=True, **{k: None}))["verdict"], A.ASK, k)
    def test_empty_facts(self):
        self.assertEqual(A.judge({"ai_image": True})["verdict"], A.ASK)
    def test_off_never_recommended_when_uncertain(self):
        import itertools
        for vals in itertools.product((True, False, None), repeat=len(A.RISKY)):
            r = A.judge(F(ai_image=True, ai_voice=True, **dict(zip(A.RISKY, vals))))
            self.assertEqual(r["recommend"] == "OFF", r["verdict"] == A.NO)
            if any(v is None for v in vals): self.assertEqual(r["recommend"], "ON")
            self.assertTrue(r["why_on"] or r["why_off"])
    def test_real_videos(self):
        by = {r["name"]: r for r in A.records(True)}
        self.assertGreater(len(by), 150)
        self.assertEqual(by["01_유언장도장_v2"]["verdict"], A.ASK)
        self.assertTrue(all(r["verdict"] == A.NO for r in by.values() if r["kind"] == "카드" and not r["facts"]["ai_image"]))
    def test_money_never_promises(self):
        items = A.scan(); r = A.money_check(items[0], items)
        self.assertEqual(set(r), set(A.MONEY_ITEMS)); self.assertNotIn("수익화 가능", str(r))
        self.assertTrue(A.EXPERT.search("변호사인 제가 상담해 드려요")); self.assertFalse(A.EXPERT.search("변호사와 상의하세요"))


class Approval(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = mock.patch.dict(os.environ, BIZ_PRIVATE=self.d.name); self.p.start()
    def tearDown(self): self.p.stop(); self.d.cleanup()
    KEY = "S:01_유언장도장_v2"
    def rec(self): return next(r for r in A.records() if r["key"] == self.KEY)
    def test_flow(self):
        self.assertIsNone(self.rec()["approved"])
        for bad in ("", "Claude", "클로드", "AI"):
            with self.assertRaises(ValueError): A.approve(self.KEY, bad, "ON")
        A.approve(self.KEY, "홍길동", "ON"); self.assertEqual(self.rec()["approved"]["final"], "ON")
        with mock.patch.object(A, "script_text", lambda m: "바뀐 대본"):  # 대본이 바뀌면 승인이 풀린다
            r = self.rec(); self.assertIsNone(r["approved"]); self.assertTrue(r["stale"])
    def test_required_cannot_be_off(self):
        with self.assertRaises(ValueError): A.approve(self.KEY, "홍길동", "OFF", {"real_person": True})
    def test_gate(self):
        with mock.patch.object(sys, "argv", ["x", "gate", "01_유언장도장_v2"]): self.assertEqual(A.main(), 1)


if __name__ == "__main__":
    unittest.main()
