"""REAL Studio editorial hook preflight (stdlib only).

Structural checks do not prove factual accuracy, quality or audience retention.
A pilot pass requires an accountable, evidence-based human/agent review of the
actual locked pilot. Do not invent scores or mark unseen media as reviewed.
"""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

VERSION = "1.0"
FORMATS = ("visionnaire", "experimentateur", "professeur", "magicien", "enqueteur", "contradicteur")
CRITERIA = {
    "clarte_immediate": 15, "pertinence_pour_public": 10,
    "contraste_et_curiosite": 20, "impact_visuel": 15,
    "alignement_image_voix_texte_son": 20, "rythme_et_valeur": 10,
    "promesse_et_exactitude": 10,
}
FAILURES = ("retard", "confusion", "irrelevance", "desinteret")
STAGES = ("concept", "pilot")
TARGETS = {"short": (2, 4), "long": (5, 30)}
MIN_SCORE = 9.0
TARGET_SCORE = 9.5

SHORT_STAGES = ("situation", "surprise", "demonstration", "reaction", "revelation", "satisfaction")


def template(fmt):
    if fmt not in TARGETS:
        raise ValueError("format must be short or long")
    data = {
        "schema_version": VERSION, "format": fmt, "project": "", "audience": "",
        "topic": "", "audience_need": "", "promise": "", "first_value": "",
        "key_visual": {"description": "", "asset_or_plan": "", "rights_or_provenance": "", "start_s": 0},
        "familiar_reference": "", "candidates": [
            {"id": str(i+1), "formats": [], "context": "", "rupture": "", "retournement": "",
             "spoken_hook": "", "curiosity_question": "", "reason": ""}
            for i in range(3)],
        "chosen_id": "", "selection_reason": "",
        "ingredients": {"subject": "", "action": "", "outcome": "", "contrast": "", "proof": "", "time": ""},
        "timing": {"topic_s": None, "first_value_s": None, "hook_end_s": None, "promise_payoff_s": None},
        "beats": [{"start_s": 0, "end_s": None, "visual": "", "voice": "", "screen_text": "", "sound": "", "intent": ""}],
        "claims": [{"claim": "", "source_or_evidence": "", "qualification": ""}],
        "retention_loop": [{"question": "", "answer": "", "next_question": ""}],
        "review": {"reviewer": "", "pilot_sha256": "", "pilot_duration_s": None,
                   "checks": {k: {"pass": None, "evidence": ""} for k in
                              ("muted", "voice_only", "full_mix", "mobile", "facts", "payoff")},
                   "failure_modes": {k: {"absent": None, "evidence": ""} for k in FAILURES},
                   "scores": {k: {"score": None, "evidence": ""} for k in CRITERIA}},
    }

    if fmt == "short":
        data["short_review"] = {
            "sha256": "", "cuts": [], "long_shots": {},
            "stages": {key: {"frame": None, "observation": ""} for key in SHORT_STAGES},
        }
    return data


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def audit(data, stage="concept", pilot=None):
    errors, warnings = [], []
    def fail(msg): errors.append(msg)
    def mapping(value, name):
        if isinstance(value, dict): return value
        fail(f"{name}: objet obligatoire"); return {}
    def array(value, name):
        if isinstance(value, list): return value
        fail(f"{name}: liste obligatoire"); return []
    def nonempty(value, name):
        if not isinstance(value, str) or not value.strip() or value.strip().lower() in {"todo", "tbd", "à définir", "n/a", "-"}:
            fail(f"{name}: renseignement obligatoire"); return False
        return True
    def number(value, name, lo=0, hi=math.inf):
        if type(value) not in (int,float) or not math.isfinite(value) or not lo <= value <= hi:
            fail(f"{name}: valeur numérique dans [{lo}, {hi}] requise"); return None
        return float(value)

    data = mapping(data, "manifest")
    if stage not in STAGES: raise ValueError("invalid stage")
    if data.get("schema_version") != VERSION: fail("version du schéma incompatible")
    fmt = data.get("format")
    if not isinstance(fmt,str) or fmt not in TARGETS: fail("format: short ou long")
    for name in ("project","audience","topic","audience_need","promise","first_value","selection_reason"):
        nonempty(data.get(name),name)
    visual = mapping(data.get("key_visual"),"key_visual")
    for name in ("description","asset_or_plan","rights_or_provenance"):
        nonempty(visual.get(name),"key_visual."+name)
    ks = number(visual.get("start_s"),"key_visual.start_s")
    if ks is not None and ks > 1: fail("le visuel clé doit apparaître dans la première seconde")
    if not data.get("familiar_reference"): warnings.append("Vérifier si une analogie familière simplifie le sujet.")
    candidates = array(data.get("candidates"),"candidates")
    candidate_ids, spoken = set(), set()
    if len(candidates) < 3: fail("préparer au moins trois variantes")
    for i,c in enumerate(candidates):
        c = mapping(c,f"candidates[{i}]")
        ident = c.get("id")
        if nonempty(ident,f"candidates[{i}].id"):
            if ident in candidate_ids: fail("identifiant de variante en double")
            candidate_ids.add(ident)
        formats = array(c.get("formats"),f"candidates[{i}].formats")
        if not formats or any(not isinstance(f,str) or f not in FORMATS for f in formats):
            fail(f"candidates[{i}]: archetype(s) inconnu(s)")
        for name in ("context","rupture","retournement","spoken_hook","curiosity_question","reason"):
            nonempty(c.get(name),f"candidates[{i}].{name}")
        line = c.get("spoken_hook")
        if isinstance(line,str) and line.strip():
            key = " ".join(line.lower().split())
            if key in spoken: fail("variantes identiques")
            spoken.add(key)
    chosen = data.get("chosen_id")
    if not isinstance(chosen,str) or chosen not in candidate_ids: fail("choisir une variante existante")
    ingredients = mapping(data.get("ingredients"),"ingredients")
    for name in ("subject","action","outcome","contrast"): nonempty(ingredients.get(name),"ingredients."+name)
    for name in ("proof","time"):
        if not ingredients.get(name): warnings.append(f"{name}: facultatif, ne rien inventer")
    timing = mapping(data.get("timing"),"timing")
    topic = number(timing.get("topic_s"),"timing.topic_s")
    value = number(timing.get("first_value_s"),"timing.first_value_s")
    end = number(timing.get("hook_end_s"),"timing.hook_end_s",0.001)
    payoff = number(timing.get("promise_payoff_s"),"timing.promise_payoff_s",0.001)
    if isinstance(fmt,str) and fmt in TARGETS:
        topic_max, value_max = TARGETS[fmt]
        if topic is not None and topic > topic_max: fail(f"sujet trop tardif (> {topic_max} s)")
        if value is not None and value > value_max: fail(f"première valeur trop tardive (> {value_max} s)")
    if end is not None and topic is not None and topic > end: fail("sujet après la fin du hook")
    if topic is not None and value is not None and value < topic: fail("valeur avant contexte déclaré")
    if payoff is not None and value is not None and payoff < value: fail("payoff avant la première valeur")
    beats = array(data.get("beats"),"beats")
    if not beats: fail("timeline vide")
    previous = 0
    for i,b in enumerate(beats):
        b = mapping(b,f"beats[{i}]")
        a = number(b.get("start_s"),f"beats[{i}].start_s")
        z = number(b.get("end_s"),f"beats[{i}].end_s")
        if a is not None and z is not None:
            if abs(a-previous)>0.025 or z<=a: fail(f"beats[{i}]: trou, chevauchement ou durée invalide")
            previous = z
        for name in ("visual","voice","screen_text","sound","intent"):
            nonempty(b.get(name),f"beats[{i}].{name}")
        txt = b.get("screen_text")
        if isinstance(txt,str) and len(txt.split())>5 and txt.lower()!="aucun": warnings.append(f"beats[{i}]: texte long; vérifier lisibilité mobile")
    if end is not None and previous + .025 < max(end, value or 0):
        fail("timeline ne couvre pas le hook et la première valeur")
    claims = array(data.get("claims"),"claims")
    if not claims: fail("aucune fiche de vérification factuelle")
    for i,c in enumerate(claims):
        c = mapping(c,f"claims[{i}]")
        for name in ("claim","source_or_evidence","qualification"):
            nonempty(c.get(name),f"claims[{i}].{name}")
    loops = array(data.get("retention_loop"),"retention_loop")
    if not loops: fail("boucle de curiosité absente")
    for i,l in enumerate(loops):
        l = mapping(l,f"retention_loop[{i}]")
        for name in ("question","answer"): nonempty(l.get(name),f"retention_loop[{i}].{name}")
        if fmt=="long" and i<len(loops)-1: nonempty(l.get("next_question"),f"retention_loop[{i}].next_question")
    concept_pass = not errors
    score = None
    if stage=="pilot":
        review = mapping(data.get("review"),"review")
        nonempty(review.get("reviewer"),"review.reviewer")
        sha = review.get("pilot_sha256")
        if not isinstance(sha,str) or not re.fullmatch(r"[0-9a-f]{64}",sha): fail("review.pilot_sha256 invalide")
        if pilot is None: fail("fournir le fichier pilote vérifié (--pilot)")
        else:
            try:
                if digest(pilot)!=sha: fail("pilote modifié depuis la revue : nouvelle revue requise")
            except OSError: fail("pilote introuvable ou illisible")
        duration=number(review.get("pilot_duration_s"),"review.pilot_duration_s",0.001)
        if duration is not None and duration+.025 < max(end or 0,value or 0,previous): fail("pilote trop court pour les moments évalués")
        checks = mapping(review.get("checks"),"review.checks")
        for name in ("muted","voice_only","full_mix","mobile","facts","payoff"):
            item=mapping(checks.get(name),"checks."+name)
            if item.get("pass") is not True: fail(f"checks.{name}: contrôle non réussi")
            nonempty(item.get("evidence"),f"checks.{name}.evidence")
        modes=mapping(review.get("failure_modes"),"review.failure_modes")
        for name in FAILURES:
            item=mapping(modes.get(name),"failure_modes."+name)
            if item.get("absent") is not True: fail(f"{name}: défaut présent ou non vérifié")
            nonempty(item.get("evidence"),f"failure_modes.{name}.evidence")
        scores=mapping(review.get("scores"),"review.scores")
        total=0;count=0
        for name,weight in CRITERIA.items():
            item=mapping(scores.get(name),"scores."+name)
            n=number(item.get("score"),f"scores.{name}.score",0,10)
            nonempty(item.get("evidence"),f"scores.{name}.evidence")
            if n is not None:
                total+=n*weight;count+=1
                if n<MIN_SCORE: fail(f"{name}: {n}/10 < {MIN_SCORE}/10")
        if count==len(CRITERIA):
            score=round(total/100,3)
            if score<TARGET_SCORE: fail(f"score pondéré {score}/10 < {TARGET_SCORE}/10")
    return {"schema_version":VERSION,"stage":stage,"concept_pass":concept_pass,
            "pilot_pass":stage=="pilot" and not errors,"score":score,
            "errors":errors,"warnings":warnings,
            "note":"Contrôles structuraux et revue documentée; aucune prédiction de performance."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    t=sub.add_parser("init");t.add_argument("--format",choices=TARGETS,required=True);t.add_argument("path",type=Path)
    c=sub.add_parser("check");c.add_argument("path",type=Path);c.add_argument("--stage",choices=STAGES,default="concept");c.add_argument("--pilot",type=Path);c.add_argument("--report",type=Path)
    d=sub.add_parser("digest");d.add_argument("path",type=Path)
    a=p.parse_args()
    if a.cmd=="init":
        with a.path.open("x",encoding="utf-8") as f: json.dump(template(a.format),f,ensure_ascii=False,indent=2)
        return 0
    if a.cmd=="digest": print(digest(a.path));return 0
    try:
        result=audit(json.loads(a.path.read_text(encoding="utf-8")),a.stage,a.pilot)
    except (OSError,ValueError) as e:
        print(f"Manifest illisible: {e}",file=sys.stderr);return 2
    out=json.dumps(result,ensure_ascii=False,indent=2)
    if a.report: a.report.write_text(out+"\n",encoding="utf-8")
    print(out)
    return 0 if result["pilot_pass" if a.stage=="pilot" else "concept_pass"] else 1

if __name__=="__main__":
    raise SystemExit(main())
