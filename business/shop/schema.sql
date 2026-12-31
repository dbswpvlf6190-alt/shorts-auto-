-- 도장찍기전에 주문 창고(Cloudflare D1). 이름·전화·주소는 받지 않는다. 메일 주소만 받는다.
CREATE TABLE IF NOT EXISTS products (id TEXT PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL CHECK (price > 0), file_key TEXT NOT NULL, on_sale INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY, product_id TEXT NOT NULL, product_name TEXT NOT NULL, amount INTEGER NOT NULL, email TEXT NOT NULL, mode TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('READY','PAID','REFUND_REQUESTED','REFUNDED')),
  payment_key TEXT UNIQUE, agreed_at TEXT NOT NULL, created_at TEXT NOT NULL, paid_at TEXT, dl_until TEXT, dl_count INTEGER NOT NULL DEFAULT 0, first_dl_at TEXT,
  refund_reason TEXT, refund_requested_at TEXT, refunded_at TEXT);
CREATE TABLE IF NOT EXISTS tokens (hash TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(id));
CREATE TABLE IF NOT EXISTS inquiries (id TEXT PRIMARY KEY, order_id TEXT, email TEXT NOT NULL, message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'OPEN', created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS hits (day TEXT NOT NULL, product_id TEXT NOT NULL, video TEXT NOT NULL DEFAULT '', visits INTEGER NOT NULL DEFAULT 0, clicks INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, product_id, video));
CREATE TABLE IF NOT EXISTS log (at TEXT NOT NULL, order_id TEXT, what TEXT NOT NULL);
