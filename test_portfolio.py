import copy,json,threading,unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from portfolio import Snapshot
from serve import handler_for

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(Path(__file__).with_name("sample.json").read_text())
        self.snapshot=Snapshot(self.data)
    def test_allowlist(self):
        self.assertEqual(len(self.snapshot.read()["entries"]),2)
        self.assertNotIn("private_notes",self.snapshot.read())
        self.assertNotIn("private_email",self.snapshot.read()["entries"][0])
    def test_update_reflected(self):
        self.data["name"]="Updated Example"
        self.snapshot.replace(self.data)
        self.assertIn("Updated Example", self.snapshot.render())
        self.assertEqual(self.snapshot.read()["name"],"Updated Example")
    def test_reject_unsafe_url(self):
        self.data["entries"][0]["url"]="javascript:alert(1)"
        with self.assertRaises(ValueError): self.snapshot.replace(self.data)
        self.assertEqual(self.snapshot.read()["entries"][0]["url"],"https://example.org/language")
    def test_duplicate_id_rejected(self):
        self.data["entries"].append(copy.deepcopy(self.data["entries"][0]))
        with self.assertRaises(ValueError): self.snapshot.replace(self.data)
    def test_escape_html(self):
        self.data["entries"][0]["title"]="<script>alert(1)</script>"
        self.snapshot.replace(self.data)
        self.assertIn("&lt;script&gt;",self.snapshot.render())
        self.assertNotIn("<script>",self.snapshot.render())
    def test_retrieval_citations(self):
        r=self.snapshot.search("language")
        self.assertEqual(r["results"][0]["source"],"https://example.org/language")
    def test_private_not_searchable(self):
        self.assertEqual(self.snapshot.search("internal draft")["status"],"no_evidence")
    def test_unknown(self):
        self.assertEqual(self.snapshot.search("astronomy")["results"],[])
    def test_input_limit(self):
        with self.assertRaises(ValueError): self.snapshot.search("a"*301)
    def test_copy_isolation(self):
        self.snapshot.read()["entries"].clear()
        self.assertEqual(len(self.snapshot.read()["entries"]),2)
    def test_http_endpoints(self):
        with ThreadingHTTPServer(("127.0.0.1",0),handler_for(self.snapshot)) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            base=f"http://127.0.0.1:{server.server_port}"
            try:
                with urlopen(base+"/api/profile",timeout=5) as response:
                    self.assertEqual(json.load(response)["name"],"Example Researcher")
                with urlopen(base+"/api/search?q=language",timeout=5) as response:
                    self.assertEqual(json.load(response)["status"],"found")
                with urlopen(base+"/",timeout=5) as response:
                    self.assertIn(b"Example Researcher",response.read())
                with self.assertRaises(HTTPError): urlopen(base+"/unknown",timeout=5)
            finally:
                server.shutdown();t.join()
if __name__=="__main__":
    unittest.main()
