"""Local read-only dashboard. Serve only on a trusted private network."""
import argparse
import hmac
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from arena import Arena

TOKEN=secrets.token_urlsafe(24)
PAGE="""<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Royale AI PC Connect</title><style>body{background:#101522;color:#e8f1ff;font:17px system-ui;padding:20px}button,input{font:inherit;padding:12px;max-width:90%}pre{white-space:pre-wrap;background:#202e40;padding:16px;border-radius:12px}</style><h1>ROYALE AI · PC Connect</h1><p>Lokales Simulator-Dashboard</p><label>Verbindungscode <input id="token" type="password" autocomplete="off"></label><p><button id="load">Status abrufen</button></p><pre id="result">Noch nicht verbunden.</pre><script>document.getElementById('load').onclick=async()=>{const r=document.getElementById('result');try{const response=await fetch('/api/status',{headers:{Authorization:'Bearer '+document.getElementById('token').value},cache:'no-store'});if(!response.ok)throw Error('Verbindung oder Code ungültig');const data=await response.json();r.textContent='PC verbunden: '+data.device+'\\nModell gespeichert: '+(data.checkpoint?'Ja':'Nein')+'\\nSimulatorkarten: '+data.cards+'\\nHinweis: '+data.note;}catch(e){r.textContent=e.message;}};</script></html>"""
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,kind):
        data=body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type",kind+"; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/":
            return self.send(200,PAGE,"text/html")
        if path!="/api/status":
            return self.send(404,"Not found","text/plain")
        if not hmac.compare_digest(self.headers.get("Authorization","").encode("utf-8"),("Bearer "+TOKEN).encode("utf-8")):
            return self.send(401,"Unauthorized","text/plain")
        try:
            import torch
            device=torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
        except ImportError:
            device="PyTorch nicht installiert"
        data={"device":device,"checkpoint":Path(__file__).with_name("neural_weights.pt").is_file(),"cards":len(Arena().players[0].cycle),"note":"Status des lokalen Simulators, keine Live-Spielverbindung."}
        self.send(200,json.dumps(data,ensure_ascii=False),"application/json")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--host",default="127.0.0.1")
    p.add_argument("--port",type=int,default=8765)
    a=p.parse_args()
    server=ThreadingHTTPServer((a.host,a.port),Handler)
    print(f"Dashboard: http://{a.host}:{a.port}\nVerbindungscode: {TOKEN}",flush=True)
    print("Nur im vertrauenswürdigen privaten WLAN nutzen. Kein Portforwarding.",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
