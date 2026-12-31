"""판매 조건을 모두 채운 유료 상품만 주문 서버에 넣을 SQL로 만든다. 서버에 보내지는 않는다.

  python -m business.biz.shop_export   → output/business/shop_products.sql"""
import sys
from . import core, store


def sql():
    q = lambda s: "'" + str(s).replace("'", "''") + "'"
    on = [p for p in core.products() if p["tier"] != "무료" and not core.can_publish(p)]
    rows = ["UPDATE products SET on_sale=0;"]  # 승인이 풀린 상품은 자동으로 판매가 멈춘다
    rows += [f"INSERT INTO products VALUES ({q(p['id'])},{q(p['name'])},{int(p['price'])},{q('live/' + p['id'] + '.pdf')},1) ON CONFLICT(id) DO UPDATE SET name=excluded.name,price=excluded.price,on_sale=1;" for p in on]
    return on, "\n".join(rows) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); on, s = sql()
    store.OUT.mkdir(parents=True, exist_ok=True); (store.OUT / "shop_products.sql").write_text(s, encoding="utf-8"); print("판매 가능한 유료 상품", len(on), "개")
