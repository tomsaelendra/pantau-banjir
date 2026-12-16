"""Ambil tinggi muka air (mm) semua pintu air DSDA DKI, simpan riwayat 48 jam ke data/tma.json."""
import json, os, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

URL = "https://poskobanjir.dsdadki.web.id/xmldata.xml"
OUT = "data/tma.json"
WIB = timezone(timedelta(hours=7))

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (pantau-banjir)"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=60).read())

try:
    db = json.load(open(OUT))
except Exception:
    db = {"stasiun": {}}

def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

for el in root:
    g = {c.tag: (c.text or "").strip() for c in el}
    sid = g.get("ID_PINTU_AIR")
    if not sid:
        continue
    st = db["stasiun"].setdefault(sid, {"h": {}})
    st["nama"] = g.get("NAMA_PINTU_AIR")
    t, v = g.get("TANGGAL", "")[:16], num(g.get("TINGGI_AIR"))
    if t and v is not None:
        st["h"][t] = v
        prev = num(g.get("TINGGI_AIR_SEBELUMNYA"))
        try:
            tp = (datetime.fromisoformat(t) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M")
            if prev is not None and tp not in st["h"]:
                st["h"][tp] = prev
        except ValueError:
            pass

batas = (datetime.now(WIB) - timedelta(hours=49)).strftime("%Y-%m-%dT%H:%M")
for st in db["stasiun"].values():
    st["h"] = {k: v for k, v in sorted(st["h"].items()) if k >= batas}
db["updated"] = datetime.now(WIB).strftime("%Y-%m-%dT%H:%M")
os.makedirs("data", exist_ok=True)
json.dump(db, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(db["stasiun"]), "stasiun")
