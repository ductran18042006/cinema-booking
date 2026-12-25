import time
from pathlib import Path
import pymysql
from flask import Flask, jsonify, request

CONFIG = dict(host="127.0.0.1", port=3306, user="root", password="")  # XAMPP default
app = Flask(__name__)

def connect(db="cinema"):
    return pymysql.connect(database=db, **CONFIG)

def reset_db():
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    sql = "\n".join(l for l in sql.splitlines() if not l.startswith("--"))
    conn = connect(None)
    with conn.cursor() as cur:
        for statement in sql.split(";"):
            if statement.strip():
                cur.execute(statement)
    conn.commit()
    conn.close()

def book(seat, user, mode):
    safe = mode == "safe"
    conn = connect()
    try:
        conn.begin()
        with conn.cursor() as cur:
            lock = " FOR UPDATE" if safe else ""   # the key difference
            cur.execute("SELECT status FROM showtime_seats "
                        "WHERE showtime_id=1 AND seat_no=%s" + lock, (seat,))
            row = cur.fetchone()
            time.sleep(3)  # widen the race window for the demo
            if not row or row[0] != "available":
                conn.rollback()
                return False
            cur.execute("UPDATE showtime_seats SET status='booked' "
                        "WHERE showtime_id=1 AND seat_no=%s", (seat,))
            table = "bookings_safe" if safe else "bookings_unsafe"
            cur.execute(f"INSERT INTO {table} (showtime_id, seat_no, user_name) "
                        "VALUES (1, %s, %s)", (seat, user))
        conn.commit()
        return True
    except pymysql.MySQLError:
        conn.rollback()
        return False
    finally:
        conn.close()

@app.get("/seats")
def seats():
    conn = connect()
    with conn.cursor() as cur:
        cur.execute("SELECT seat_no, status FROM showtime_seats ORDER BY seat_no")
        all_seats = cur.fetchall()
        cur.execute("SELECT seat_no, user_name FROM bookings_safe UNION ALL "
                    "SELECT seat_no, user_name FROM bookings_unsafe")
        owners = cur.fetchall()
    conn.close()
    return jsonify([{"seat": s, "status": st, "owners": [u for x, u in owners if x == s]}
                    for s, st in all_seats])

@app.post("/book")
def book_route():
    d = request.get_json()
    return jsonify(ok=book(d["seat"], d["user"][:50], d["mode"]))

@app.post("/reset")
def reset_route():
    reset_db()
    return jsonify(ok=True)

@app.get("/")
def home():
    return PAGE

PAGE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đặt vé xem phim</title>
<style>
body{font-family:system-ui,sans-serif;background:#161b33;color:#f3f1ff;max-width:560px;margin:24px auto;padding:0 12px;text-align:center}
.screen{border-top:5px solid #cfd8ff;border-radius:50%;height:24px;margin-top:24px}
#map{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}
button,input,select{font:inherit;padding:8px;border-radius:6px;border:0}
#map button{min-height:64px;background:#8fe3b0;cursor:pointer}
#map button.booked{background:#697097;color:#fff}
#map button.double{background:#ff6b6b;color:#000}
</style>
<h1>Đặt vé xem phim</h1>
<input id="user" placeholder="Tên của bạn">
<select id="mode"><option value="unsafe">Không khóa (lỗi)</option>
<option value="safe">Có khóa FOR UPDATE</option></select>
<button onclick="reset()">Đặt lại</button>
<p id="msg" aria-live="polite">Chọn một ghế</p><div class="screen"></div><div id="map"></div>
<script>
const $=id=>document.getElementById(id);
async function load(){
  const data=await (await fetch('/seats')).json();
  $('map').replaceChildren(...data.map(s=>{
    const b=document.createElement('button');
    b.textContent=[s.seat,...s.owners].join(' ');
    b.className=s.owners.length>1?'double':s.status;
    b.onclick=()=>book(s.seat);
    return b;
  }));
}
async function post(url,body){
  return (await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
}
async function book(seat){
  const user=$('user').value.trim();
  if(!user){$('msg').textContent='Nhập tên trước đã';return;}
  $('msg').textContent='Đang đặt '+seat+'...';
  const r=await post('/book',{seat,user,mode:$('mode').value});
  $('msg').textContent=r.ok?'Đặt thành công '+seat:'Ghế '+seat+' đã có người đặt';
  load();
}
async function reset(){await post('/reset',{});load();}
load();setInterval(load,2000);
</script>"""

if __name__ == "__main__":
    reset_db()
    app.run(debug=False, threaded=True)
