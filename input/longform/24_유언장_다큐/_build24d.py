"""원본 24번 meta.json에서 판결문과 다른 표현만 바로잡아 다큐판 meta.json을 만든다(1/2 사장님 "개선판 등록하자"). 나머지 대본은 원본 그대로."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(D, "..", "24_유언장빈칸5개", "meta.json"), encoding="utf-8").read()
FIX = [("한 분이 땅과 집을 자녀 네 명에게", "한 분이 부동산을 자녀 네 명에게"), ("유언장에 적힌 집을 팔았습니다.", "유언장에 적힌 부동산을 팔았습니다."), ("집을 판 돈도 같은 비율로", "부동산을 판 돈도 같은 비율로"),
       ("유언장에 적은 집을 팔았다면", "유언장에 적은 부동산을 팔았다면"), ("유언을 남기고 5년이 지난 때였어요.", "유언을 남기고 거의 5년이 지난 때였어요.")]
for a, b in FIX:
    assert a in s, a; s = s.replace(a, b)
m = json.loads(s); json.dump(m, open(os.path.join(D, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
