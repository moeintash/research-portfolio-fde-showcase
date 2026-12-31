from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from pathlib import Path
import json
from portfolio import Snapshot

def handler_for(snapshot):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            p=urlsplit(self.path)
            try:
                if p.path=="/":
                    self.respond(200,snapshot.render().encode(),"text/html; charset=utf-8")
                elif p.path=="/api/profile":
                    self.json(200,snapshot.read())
                elif p.path=="/api/search":
                    self.json(200,snapshot.search(parse_qs(p.query).get("q",[""])[0]))
                else:
                    self.json(404,{"error":"not_found"})
            except ValueError:
                self.json(400,{"error":"invalid_request"})
        def json(self,status,body):
            self.respond(status,json.dumps(body,ensure_ascii=False).encode(),"application/json; charset=utf-8")
        def respond(self,status,body,kind):
            self.send_response(status)
            self.send_header("Content-Type",kind)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(body)
        def log_message(self,*args): pass
    return Handler

if __name__=="__main__":
    snapshot=Snapshot(json.loads(Path(__file__).with_name("sample.json").read_text(encoding="utf-8")))
    with ThreadingHTTPServer(("127.0.0.1",8080),handler_for(snapshot)) as server:
        print("Sample public portfolio at http://127.0.0.1:8080/")
        server.serve_forever()
