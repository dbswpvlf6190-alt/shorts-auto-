"""상품 시스템 시험. 임시 폴더에서만 돌고 진짜 장부·승인 기록은 건드리지 않는다."""
import http.client, json, os, re, shutil, tempfile, threading, unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode
from business.biz import admin, core, design, money, pages, render, report, shop_export, store

W = "홍길동"


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); d = Path(self.t.name)
        self.ps = [mock.patch.dict(os.environ, BIZ_PRIVATE=str(d / "p")), mock.patch.object(store, "OUT", d / "o")]
        for p in self.ps: p.start()
        (d / "p" / "원고").mkdir(parents=True); self.write("## 다섯 칸\n\n민법 제1066조를 봅니다(2006다25103).\n")
        (d / "p" / "PDF").mkdir(); self.fake_pdf("guide-will", False)
    def tearDown(self):
        for p in self.ps: p.stop()
        self.t.cleanup()
    def write(self, s): (store.private_dir() / "원고" / "guide-will.md").write_text(s, encoding="utf-8")
    def fake_pdf(self, pid, draft, body=b"%PDF fake"):
        core.pdf_path(pid).parent.mkdir(exist_ok=True); core.pdf_path(pid).write_bytes(body); st = store.load("state", {})
        st.setdefault(pid, {})["pdf"] = {"at": "", "fp": core.fingerprint(core.product(pid)), "sha": core.file_hash(core.pdf_path(pid)), "pages": 3, "draft": draft}; store.save("state", st)
    def approve(self, pid="guide-will"):
        core.stamp(pid, "fact", W); core.stamp(pid, "legal", W, "김변호사 2027-01-10"); core.stamp(pid, "approve", W)
    def ready(self):
        self.approve(); store.save("seller", dict.fromkeys(core.SELLER, "값")); store.save("shop", {"open": True})
        for r in core.risks(): core.check_risk(r["id"], W, "확인했습니다")


class Data(Base):
    def test_all_data_fits(self): self.assertEqual(core.validate_all(), [])
    def test_brief_products(self):
        n = {p["name"]: p["price"] for p in core.products()}; self.assertEqual(sorted(n.values()), [0] * 4 + [9900] * 3 + [29900] * 3)
    def test_no_other_business(self):
        for f in [*store.BIZ.rglob("*.json"), *store.BIZ.rglob("*.html"), *(store.BIZ / "content").glob("*.md")]:
            self.assertIsNone(core.OTHER_BIZ.search(f.read_text(encoding="utf-8")), f)
    def test_no_secret_or_private_file_in_repo(self):
        import subprocess
        out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "business", "business_private"], cwd=store.ROOT, capture_output=True, encoding="utf-8").stdout
        self.assertNotIn("guide-will", out); self.assertNotIn("business_private", out); self.assertNotIn(".pdf", out)
        for f in store.BIZ.rglob("*.*"):
            if f.suffix in (".py", ".mjs", ".js", ".toml", ".json", ".md", ".html"): self.assertIsNone(re.search(r"(?:test|live)_[gsc]*[sc]k_[A-Za-z0-9]{12,}|AIza[\w-]{30,}", f.read_text(encoding="utf-8")), f)


class Gates(Base):
    def test_only_people_can_sign(self):
        for bad in ("", " ", "Claude", "AI", "클로드", "claude opus", "봇"):
            for k in core.STAMPS:
                with self.assertRaises(ValueError): core.stamp("guide-will", k, bad, "메모메모")
    def test_order_is_enforced(self):
        with self.assertRaises(ValueError): core.stamp("guide-will", "approve", W)
        core.stamp("guide-will", "fact", W)
        with self.assertRaises(ValueError): core.stamp("guide-will", "approve", W)
        with self.assertRaises(ValueError): core.stamp("guide-will", "legal", W, "")
        core.stamp("guide-will", "legal", W, "김변호사 2027-01-10"); core.stamp("guide-will", "approve", W); self.assertEqual(core.stage(core.product("guide-will")), "승인됨")
    def test_any_change_cancels(self):
        self.approve(); p = core.product("guide-will"); good = core.manuscript(p); self.write(good + "."); self.assertFalse(core.stamps(p)["approve"]["valid"]); self.assertFalse(core.stamps(p)["legal"]["valid"])
        self.write(good); self.assertTrue(core.stamps(p)["approve"]["valid"]); core.pdf_path("guide-will").write_bytes(b"other"); self.assertFalse(core.stamps(p)["approve"]["valid"])
        self.fake_pdf("guide-will", False, b"new pdf"); self.assertFalse(core.stamps(p)["approve"]["valid"])  # 새 PDF는 다시 승인
        self.fake_pdf("guide-will", False); self.assertFalse(core.stamps({**p, "price": 29900})["approve"]["valid"])
    def test_draft_pdf_or_todo_blocks(self):
        core.stamp("guide-will", "fact", W); core.stamp("guide-will", "legal", W, "김변호사 확인"); self.fake_pdf("guide-will", True)
        with self.assertRaises(ValueError): core.stamp("guide-will", "approve", W)
        self.write("## 가\n\n[검수필요: 확인]\n"); self.assertTrue(any("검수 표시" in x for x in core.missing(core.product("guide-will"))))
    def test_unread_case_and_bad_words(self):
        p = core.product("guide-will"); self.assertIn("원문을 읽지 않은 판결: 2015다236141", core.problems({**p, "cases": p["cases"] + ["2015다236141"]})); self.assertTrue(core.problems({**p, "cases": ["2099다1"]}))
        for t in ("이것만 알면 무조건 됩니다", "대법원 2099다12345 판결", "상법 제730조", "신년운세"):
            self.write(t)
            with self.assertRaises(ValueError): core.stamp("guide-will", "fact", W)
    def test_date_is_not_case_number(self): self.assertEqual(core.CASE_NO.findall("2026년 12월, 123억 원, 9,900원, 제1항 2호"), [])
    def test_paid_needs_everything(self):
        p = core.product("guide-will"); self.approve(); self.assertEqual(len(core.can_publish(p)), 3); self.assertEqual(shop_export.sql()[0], [])
        self.ready(); self.assertEqual(core.can_publish(p), []); on, sql = shop_export.sql(); self.assertEqual([x["id"] for x in on], ["guide-will"]); self.assertIn("9900", sql)
        core.check_risk("tax", W, "", True); self.assertTrue(core.can_publish(p)); self.assertEqual(shop_export.sql()[0], [])
    def test_suggest_is_by_topic(self):
        self.assertIn("guide-will", [p["id"] for p in core.suggest("유언")]); self.assertEqual(core.suggest("종부세"), []); self.assertNotIn("guide-will", [p["id"] for p in core.suggest("부동산 계약")])


class Pages(Base):
    def test_law_name_kept_on_one_line_without_swallowing_the_paragraph(self):
        # "<p>민법 제1066조" 전체를 묶어 버려 글자가 잘린 적이 있다(12/31)
        h = design.document(core.product("guide-will"))
        self.assertIn('<p><span class="nb">민법 제1066조</span>를', h)
    def test_every_required_part(self):
        pages.build(); h = (store.OUT / "site/guide-will/index.html").read_text(encoding="utf-8")
        for x in ("유언장 법률정보 가이드", "받는 자료", "이런 분께", "차례", "9,900원", "받기 전에", "환불과 교환", "법률정보 안내", "출처와 참고자료", "미리보기", "준비 중", "noindex", "law.go.kr"): self.assertIn(x, h)
        self.assertNotIn("구매하기", h)
        for w in core.BANNED: self.assertNotIn(w, h)
    def test_public_only_approved_and_no_paid_pdf(self):
        self.assertEqual(pages.build(True), []); self.ready(); self.assertEqual(pages.build(True), ["guide-will"]); self.assertIn("구매하기", (store.OUT / "public/guide-will/index.html").read_text(encoding="utf-8")); self.assertEqual(list((store.OUT / "public").rglob("*.pdf")), [])
    def test_foreign_folder_is_kept(self):
        d = store.OUT / "site"; d.mkdir(parents=True); (d / "남의파일.txt").write_text("x"); pages.build(); self.assertTrue((d / "남의파일.txt").exists())
    def test_draft_cover_and_html_is_escaped(self):
        p = core.product("guide-will"); self.assertIn("검수 전", design.document(p, True)); self.assertNotIn("검수 전", design.document(p, False)); self.assertIn("&lt;script&gt;", pages.page({**p, "name": "<script>"}, False, []))
        self.write("[검수필요: 가]")
        with self.assertRaises(ValueError): design.document(p, False)


class Money(Base):
    def test_numbers(self):
        for _ in range(3): money.add("sale", "2027-01-05", 9900, "guide-will")
        money.add("sale", "2027-01-06", 29900, "pack-inherit"); money.add("refund", "2027-01-07", 9900, "guide-will"); money.add("fee", "2027-01-07", 370, "guide-will"); money.add("ops", "2027-01-08", 5000); money.add_traffic("2027-01-05", "guide-will", 60, 5); money.add_traffic("2027-01-05", "guide-will", 30, 4)
        s = money.summary(); g = s["by_product"]["guide-will"]; self.assertEqual((s["revenue"], s["refund"], s["net"], s["sales"]), (59600, 9900, 44330, 4)); self.assertEqual((g["visits"], g["conversion"], g["aov"]), (30, .1, 9900)); self.assertAlmostEqual(g["refund_rate"], 1 / 3)
        x = money.goal("2027-01-20"); self.assertEqual((x["goal"], x["actual"], x["scenario_total"]), (3000000, 49700, 3083000)); self.assertEqual(x["actual_counts"], {9900: 2, 29900: 1}); self.assertEqual(money.goal("2027-02-01")["actual"], 0)
    def test_empty_is_unknown_not_zero(self): s = money.summary(); self.assertIsNone(s["conversion"]); self.assertIsNone(s["refund_rate"])
    def test_bad_input(self):
        for a in (("sale", "2027-01-01", 0, "guide-will"), ("sale", "2027-01-01", 9900, "nope"), ("sale", "2027-13-01", 9900, "guide-will"), ("refund", "2027-01-01", 9900, "guide-will"), ("x", "2027-01-01", 1)):
            with self.assertRaises(ValueError): money.add(*a)
        for memo in ("a@b.com", "010-1234-5678"):
            with self.assertRaises(ValueError): money.add("ops", "2027-01-01", 10, memo=memo)
    def test_same_order_once(self): self.assertTrue(money.add("sale", "2027-01-05", 9900, "guide-will", ref="dj_1")); self.assertFalse(money.add("sale", "2027-01-05", 9900, "guide-will", ref="dj_1"))
    def test_month_edges(self): self.assertEqual(money.month("2027-02-10"), ("2027-02-01", "2027-02-28")); self.assertEqual(money.month("2026-12-31"), ("2026-12-01", "2026-12-31"))


class Report(Base):
    YT = {"at": "", "days": 28, "names": {"a": "부모님 상속 이야기", "b": "종부세"}, "comments": None, "week": [], "month": [{"video": "a", "views": 100}, {"video": "b", "views": 5}]}
    def test_ten_parts_and_no_forecast(self):
        s = report.sections(self.YT); self.assertEqual(len(s), 10); t = json.dumps(s, ensure_ascii=False); self.assertNotIn("예상 매출", t); self.assertIn("읽지 못합니다", t); self.assertIn("3편 이상 쌓이면", t); self.assertLessEqual(len(s[9][1]), 3)
    def test_questions_make_ideas(self):
        store.save("case_notes", {"2012다71688": {"questions": ["주소는 어디까지 쓰나요"] * 3}}); s = dict(report.sections(self.YT)); self.assertIn("질문 3개", s["신규 상품 아이디어"][0])


class Admin(Base):
    def setUp(self): super().setUp(); self.s = admin.serve(0); self.p = self.s.server_address[1]; threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def tearDown(self): self.s.shutdown(); self.s.server_close(); super().tearDown()
    def req(self, m, path, body=None, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.p); c.request(m, path, body and urlencode(body), {"Host": host or f"127.0.0.1:{self.p}", "Content-Type": "application/x-www-form-urlencoded"}); r = c.getresponse(); return r.status, r.read().decode("utf-8", "replace"), r.getheader("Location") or ""
    def test_tabs(self):
        for k, t in admin.TABS: s, b, _ = self.req("GET", "/" + k); self.assertEqual(s, 200); self.assertNotIn("화면을 만들지 못했습니다", b, t)
    def test_outsiders(self):
        self.assertEqual(self.s.server_address[0], "127.0.0.1"); self.assertEqual(self.req("GET", "/", host="evil.example")[0], 403); self.assertEqual(self.req("POST", "/", {"act": "shop", "open": 1})[0], 403)
        for p in ("/site/../p/state.json", "/site/%2e%2e/%2e%2e/p/ledger.json", "/pdf/../state", "/state.json"): self.assertEqual(self.req("GET", p)[0], 404, p)
    def test_buttons(self):
        P = lambda path, **b: self.req("POST", path, {"key": admin.KEY, **b}); self.assertIn("bad=1", P("/risks", act="shop", who=W, open="1")[2]); self.assertFalse(store.load("shop", {}).get("open"))
        self.assertNotIn("bad=1", P("/money", act="ledger", kind="sale", day="2027-01-05", product="guide-will", amount=9900, count=1)[2]); self.assertEqual(money.summary()["sales"], 1)
        self.assertIn("bad=1", P("/products", act="stamp", id="guide-will", kind="fact", who="Claude")[2]); P("/products", act="stamp", id="guide-will", kind="fact", who=W); self.assertTrue(core.stamps(core.product("guide-will"))["fact"]["valid"])
        self.assertIn("bad=1", P("/cases", act="case", id="2012다71688", questions="010-1234-5678로 연락")[2]); P("/cases", act="case", id="2012다71688", interest="높음", questions="<script>질문</script>"); self.assertIn("&lt;script&gt;", self.req("GET", "/cases")[1])
        x = {f"f_{k}": "no" for k in admin.ai_label.FACTS}; self.assertNotIn("bad=1", P("/ai", act="ai", id="S:01_유언장도장_v2", who=W, final="ON", **{**x, "f_realistic": "yes", "f_ai_image": "yes"})[2]); self.assertIn("승인됨: ON", self.req("GET", "/ai")[1])


if __name__ == "__main__": unittest.main()
