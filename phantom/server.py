"""Private-LAN PHANTOM preview and authenticated device telemetry."""
import argparse, hmac, json, os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
TOKEN=os.environ.get("PHANTOM_DEVICE_TOKEN","")
LOCK=threading.Lock()
DEVICES={}
PATTERNS=("orbit","spiral","wave","clock","grid","flower")
STATE={"pattern":"orbit","brightness":20}
class Handler(BaseHTTPRequestHandler):
    def send(self,data,status=200,kind="application/json"):
        data=data if isinstance(data,bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        self.wfile.write(data)
    def authorized(self):
        return bool(TOKEN) and hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+TOKEN)
    def do_GET(self):
        p=urlsplit(self.path).path
        if p=="/": return self.send((ROOT/"index.html").read_bytes(),kind="text/html; charset=utf-8")
        if p=="/api/health": return self.send({"ok":True,"service":"nake-phantom","mode":"preview"})
        if p=="/api/status":
            with LOCK:
                now=time.time()
                ds=[dict(v,online=now-v["last_seen"]<15) for v in DEVICES.values()]
            return self.send({"devices":ds,"physical_online":any(d["online"] for d in ds),"motor_control":False})
        if p=="/api/device/config":
            if not self.authorized(): return self.send({"error":"unauthorized"},401)
            return self.send({"mode":"headless","pattern":"orbit","brightness":0,"motor_control":False})
        return self.send({"error":"not found"},404)
    def do_POST(self):
        if self.path!="/api/device/heartbeat": return self.send({"error":"not found"},404)
        if not self.authorized(): return self.send({"error":"unauthorized"},401)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<1 or n>2048: raise ValueError()
            v=json.loads(self.rfile.read(n))
            ident=v["id"]
            if not isinstance(ident,str) or not 1<=len(ident)<=64 or not all(c.isalnum() or c in "-_" for c in ident): raise ValueError()
            with LOCK:
                if ident not in DEVICES and len(DEVICES)>=32: return self.send({"error":"device limit"},429)
                DEVICES[ident]={"id":ident,"ip":self.client_address[0],"mode":"headless","rssi":int(v.get("rssi",0)),"uptime_s":max(0,int(v.get("uptime_s",0))),"last_seen":time.time(),"firmware":str(v.get("firmware",""))[:40]}
        except (ValueError,KeyError,TypeError,AttributeError): return self.send({"error":"invalid heartbeat"},400)
        return self.send({"ok":True})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--bind",default="127.0.0.1");p.add_argument("--port",type=int,default=18935);a=p.parse_args()
    ThreadingHTTPServer((a.bind,a.port),Handler).serve_forever()
