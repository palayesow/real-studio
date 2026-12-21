import copy
import unittest
from storytelling.audience_intelligence import audit

PACKET = {
 "sources": [{"id":"a","kind":"audience","origin":"sample"},
             {"id":"f","kind":"fact","url":"https://example.org","verified":True}],
 "questions":[{"id":"q","text":"Why?","impact":3,"gap":2,"visual":3,"required":True,"audience_evidence":["a"]}],
 "claims":[{"id":"c","sources":["f"],"status":"supported"}],
 "scenes":[{"id":"s","beat":"setup","emotion":"wonder","visual":"diagram","narration":"Answer","answers":["q"],"claims":["c"]}],
 "promises":[{"id":"p","questions":["q"],"due_scene":"s"}]
}
class AuditTests(unittest.TestCase):
    def setUp(self): self.p = copy.deepcopy(PACKET)
    def test_pass(self): self.assertTrue(audit(self.p)["passed"])
    def test_missing_answer(self):
        self.p["scenes"][0]["answers"]=[]
        self.assertFalse(audit(self.p)["passed"])
    def test_unverified_fact(self):
        self.p["sources"][1]["verified"]=False
        self.assertFalse(audit(self.p)["passed"])
    def test_unknown_reference(self):
        self.p["scenes"][0]["claims"]=["none"]
        self.assertFalse(audit(self.p)["passed"])
    def test_duplicate_origin(self):
        self.p["sources"].append({"id":"b","kind":"audience","origin":"sample"})
        self.p["questions"][0]["audience_evidence"].append("b")
        self.assertEqual(audit(self.p)["ranking"][0]["independent_origin_labels"],1)
    def test_late_promise(self):
        self.p["scenes"].insert(0,{"id":"early","beat":"setup","emotion":"wonder","visual":"diagram","narration":"Hook"})
        self.p["promises"][0]["due_scene"]="early"
        self.assertFalse(audit(self.p)["passed"])
    def test_duplicate_id(self):
        self.p["questions"].append(copy.deepcopy(self.p["questions"][0]))
        self.assertFalse(audit(self.p)["passed"])
    def test_hypothesis(self):
        self.p["questions"][0]["audience_evidence"]=[]
        r=audit(self.p)
        self.assertTrue(r["passed"])
        self.assertEqual(r["ranking"][0]["evidence"],"hypothesis")
if __name__ == "__main__": unittest.main()

