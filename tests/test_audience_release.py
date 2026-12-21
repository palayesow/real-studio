import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_audience_intelligence import PACKET
from storytelling.audience_release import gate, digest, packet_digest

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.media = Path(self.temp.name)/"film.mp4"
        self.media.write_bytes(b"test")
        self.p = copy.deepcopy(PACKET)
        self.r = {"packet_sha256":packet_digest(self.p),
          "media":{"kind":"final","version":"V1","sha256":digest(self.media),"duration_seconds":5},
          "coverage":[{"id":"q","status":"complete","semantic_reviewed":True,"reason":"Explicit answer",
                       "evidence":[{"start":1,"end":3,"medium":"film","channel":"voice","observed":"Answer in final edit","payoffs":["p"]}]}],
          "promise_deadlines_seconds":{"p":3},
          "approval":{"editor":"E","reviewer":"R","approved":True}}
        self.probe = patch("subprocess.check_output", return_value="5.0")
        self.probe.start()
        self.addCleanup(self.probe.stop)
    def result(self, baseline=None): return gate(self.p,self.r,self.media,baseline)
    def fail(self, fragment):
        result=self.result()
        self.assertFalse(result["passed"])
        self.assertTrue(any(fragment in x for x in result["errors"]),result)
    def test_pass(self): self.assertTrue(self.result()["passed"])
    def test_partial(self):
        self.r["coverage"][0]["status"]="partial"; self.fail("required")
    def test_absent(self):
        self.r["coverage"]=[]; self.fail("missing review")
    def test_duplicate(self):
        self.r["coverage"]*=2; self.fail("duplicate")
    def test_guide_only(self):
        self.r["coverage"][0]["evidence"][0]["medium"]="guide"; self.fail("invalid film evidence")
    def test_bad_time(self):
        self.r["coverage"][0]["evidence"][0]["end"]=10; self.fail("invalid film evidence")
    def test_stale_media(self):
        self.media.write_bytes(b"new"); self.fail("hash mismatch")
    def test_stale_packet(self):
        self.p["questions"][0]["text"]="Changed"; self.fail("current question packet")
    def test_preview(self):
        self.r["media"]["kind"]="preview"; self.fail("preview")
    def test_semantics(self):
        self.r["coverage"][0]["semantic_reviewed"]=False; self.fail("semantic review")
    def test_no_approval(self):
        self.r["approval"]["reviewer"]="E"; self.fail("independent")
    def test_payoff(self):
        self.r["promise_deadlines_seconds"]["p"]=2; self.fail("payoff")
    def test_regression(self):
        old=copy.deepcopy(self.r); self.r["coverage"][0]["status"]="partial"
        self.assertIn("q: regression against frozen baseline",self.result(old)["errors"])
    def test_duration(self):
        self.r["media"]["duration_seconds"]=9; self.fail("duration mismatch")
    def test_unknown_id(self):
        self.r["coverage"].append({"id":"fake"}); self.fail("unknown coverage")

if __name__ == "__main__": unittest.main()
