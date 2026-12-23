import copy
import json
import tempfile
import unittest
from pathlib import Path
from studio import hook_gate as h
from studio.illustration_gate import Shot
from studio.production_gate import audit as release

def example(fmt="short"):
    x=h.template(fmt)
    x.update(project="EXEMPLE FICTIF — test",audience="curieux",topic="récupération au freinage",
             audience_need="comprendre d'où vient l'énergie",promise="voir le trajet de l'énergie",
             first_value="le moteur-générateur produit un courant",familiar_reference="dynamo de vélo",
             key_visual={"description":"roue entraînant un générateur","asset_or_plan":"animation originale à réaliser",
                         "rights_or_provenance":"original","start_s":0},
             chosen_id="1",selection_reason="mécanisme visible et contraste concret",
             ingredients={"subject":"la voiture","action":"freiner","outcome":"récupérer de l'énergie",
                          "contrast":"perte vs récupération","proof":"","time":""})
    x["candidates"]=[dict(id=str(i+1),formats=[f],context="freinage",rupture="énergie perdue",
                         retournement="une part est récupérée",spoken_hook=s,curiosity_question="comment ?",
                         reason="démo concrète") for i,(f,s) in enumerate([
                            ("contradicteur","Freiner ne fait pas que perdre de l'énergie."),
                            ("experimentateur","Regardons ce que fait ce moteur lors du freinage."),
                            ("enqueteur","Où va l'énergie quand cette voiture ralentit ?")])]
    x["timing"]={"topic_s":1,"first_value_s":3,"hook_end_s":4,"promise_payoff_s":12}
    x["beats"]=[dict(start_s=0,end_s=2,visual="roue",voice="la voiture freine",screen_text="Le freinage",
                     sound="roulement discret",intent="contexte"),
                dict(start_s=2,end_s=4,visual="générateur et flèches",voice="une partie devient électrique",
                     screen_text="Énergie récupérée",sound="moteur et voix claire",intent="valeur")]
    x["claims"]=[dict(claim="une part de l'énergie cinétique peut être récupérée",source_or_evidence="fixture factice pour test",
                      qualification="pertes, limites de puissance et batterie")]
    x["retention_loop"]=[dict(question="où va l'énergie ?",answer="vers le générateur et la batterie",next_question="")]
    return x

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"fixture.bin"
        self.path.write_bytes(b"fixture; non-video; mock review for unit test only")
    def reviewed(self,fmt="short"):
        x=example(fmt);r=x["review"];r["reviewer"]="TEST ONLY — simulated, not a production review"
        r["pilot_sha256"]=h.digest(self.path);r["pilot_duration_s"]=4
        for item in r["checks"].values(): item.update({"pass":True,"evidence":"synthetic test evidence"})
        for item in r["failure_modes"].values(): item.update(absent=True,evidence="synthetic test evidence")
        for item in r["scores"].values(): item.update(score=9.6,evidence="synthetic test evidence")
        if fmt == "short":
            row = x["short_review"]
            row.update(sha256=r["pilot_sha256"], cuts=[0])
            for i, event in enumerate(row["stages"].values()):
                event.update(frame=i, observation="synthetic stage")
        return x
    def test_empty_templates_block(self):
        for fmt in h.TARGETS:
            self.assertFalse(h.audit(h.template(fmt))["concept_pass"])
    def test_concept_both_formats(self):
        for fmt in h.TARGETS:
            r=h.audit(example(fmt));self.assertTrue(r["concept_pass"],r["errors"])
            self.assertFalse(r["pilot_pass"])
    def test_missing_candidates(self):
        x=example();x["candidates"].pop();self.assertFalse(h.audit(x)["concept_pass"])
    def test_duplicate_candidates(self):
        x=example();x["candidates"][1]["spoken_hook"]=x["candidates"][0]["spoken_hook"]
        self.assertFalse(h.audit(x)["concept_pass"])
    def test_late_short(self):
        x=example();x["timing"]["topic_s"]=2.5;self.assertFalse(h.audit(x)["concept_pass"])
    def test_late_visual(self):
        x=example();x["key_visual"]["start_s"]=1.2;self.assertFalse(h.audit(x)["concept_pass"])
    def test_gap(self):
        x=example();x["beats"][1]["start_s"]=3;self.assertFalse(h.audit(x)["concept_pass"])
    def test_proof_optional(self):
        self.assertTrue(h.audit(example())["concept_pass"])
    def test_pilot_check_both_formats(self):
        for fmt in h.TARGETS:
            r=h.audit(self.reviewed(fmt),"pilot",self.path)
            self.assertTrue(r["pilot_pass"],r["errors"])
    def test_review_required(self):
        self.assertFalse(h.audit(example(),"pilot",self.path)["pilot_pass"])
    def test_no_pilot(self):
        self.assertFalse(h.audit(self.reviewed(),"pilot")["pilot_pass"])
    def test_revised_pilot_invalid(self):
        x=self.reviewed();self.path.write_bytes(b"changed")
        self.assertFalse(h.audit(x,"pilot",self.path)["pilot_pass"])
    def test_low_individual_score(self):
        x=self.reviewed();x["review"]["scores"]["impact_visuel"]["score"]=8.8
        self.assertFalse(h.audit(x,"pilot",self.path)["pilot_pass"])
    def test_low_mean(self):
        x=self.reviewed()
        for i in x["review"]["scores"].values(): i["score"]=9.2
        self.assertFalse(h.audit(x,"pilot",self.path)["pilot_pass"])
    def test_four_failures_block(self):
        for f in h.FAILURES:
            x=self.reviewed();x["review"]["failure_modes"][f]["absent"]=False
            self.assertFalse(h.audit(x,"pilot",self.path)["pilot_pass"])
    def test_missing_review_evidence(self):
        x=self.reviewed();x["review"]["checks"]["muted"]["evidence"]=""
        self.assertFalse(h.audit(x,"pilot",self.path)["pilot_pass"])
    def test_missing_fact(self):
        x=example();x["claims"][0]["source_or_evidence"]=""
        self.assertFalse(h.audit(x)["concept_pass"])
    def test_illustration_and_hook_both_required(self):
        shot=Shot(0,24,"test","animation","animation","original",reconstruction=True,review_score=9.6)
        reviewed = self.reviewed()
        self.assertTrue(release(reviewed,self.path,[shot],24)["release_pass"])
        del reviewed["short_review"]
        self.assertFalse(release(reviewed,self.path,[shot],24)["release_pass"])
        self.assertTrue(release(self.reviewed("long"),self.path,[shot],24)["release_pass"])
        self.assertFalse(release(example(),self.path,[shot],24)["release_pass"])
        self.assertFalse(release(self.reviewed(),self.path,[shot],48)["release_pass"])
    def test_invalid_types(self):
        x=example();x["timing"]["topic_s"]=True
        self.assertFalse(h.audit(x)["concept_pass"])

if __name__=="__main__": unittest.main()
