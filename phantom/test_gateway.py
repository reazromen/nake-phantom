import json, os, subprocess, sys, time, unittest, urllib.request, urllib.error, socket
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class Gateway(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s=socket.socket();s.bind(("127.0.0.1",0));cls.port=s.getsockname()[1];s.close()
        cls.token="test-only-not-production-token-1234"
        cls.base=f"http://127.0.0.1:{cls.port}"
        cls.proc=subprocess.Popen([sys.executable,str(ROOT/"server.py"),"--port",str(cls.port)],env=dict(os.environ,PHANTOM_DEVICE_TOKEN=cls.token),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for i in range(50):
            try: urllib.request.urlopen(cls.base+"/api/health",timeout=.2);break
            except OSError:time.sleep(.05)
        else: raise RuntimeError("gateway unavailable")
    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate();cls.proc.wait(timeout=5)
    def request(self,path,body=None,token=None):
        headers={"Content-Type":"application/json"}
        if token: headers["Authorization"]="Bearer "+token
        req=urllib.request.Request(self.base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=3) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:return e.code,json.load(e)
    def test_01_health(self):
        self.assertTrue(self.request("/api/health")[1]["ok"])
    def test_02_offline(self):
        self.assertFalse(self.request("/api/status")[1]["physical_online"])
    def test_03_unauthorized(self):
        self.assertEqual(self.request("/api/device/heartbeat",{"id":"test"})[0],401)
    def test_04_bad_input(self):
        self.assertEqual(self.request("/api/device/heartbeat",{"id":"<bad>"},self.token)[0],400)
    def test_05_authenticated_telemetry(self):
        self.assertEqual(self.request("/api/device/heartbeat",{"id":"test-fixture","rssi":-42,"uptime_s":12,"firmware":"test-only"},self.token)[0],200)
        v=self.request("/api/status")[1];self.assertTrue(v["physical_online"]);self.assertEqual(v["devices"][0]["rssi"],-42);self.assertFalse(v["motor_control"])
    def test_06_config(self):
        self.assertEqual(self.request("/api/device/config")[0],401)
        self.assertEqual(self.request("/api/device/config",token=self.token)[1]["brightness"],0)
    def test_07_ui(self):
        self.assertIn(b"LOCAL SIMULATOR",urllib.request.urlopen(self.base).read())
if __name__=="__main__":unittest.main(verbosity=2)
