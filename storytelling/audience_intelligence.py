"""REAL Audience Intelligence: offline editorial input validation and story audit."""
import argparse
import json
from pathlib import Path

def audit(packet):
    errors, warnings = [], []
    def error(msg):
        errors.append(msg)
    def index(key):
        result = {}
        for item in packet.get(key, []):
            i = item.get("id")
            if not isinstance(i, str) or not i or i in result:
                error(f"{key}: invalid or duplicate id {i!r}")
            else:
                result[i] = item
        return result
    sources, questions, claims, scenes, promises = (
        index(k) for k in ("sources", "questions", "claims", "scenes", "promises"))
    if not questions or not scenes or not promises:
        error("questions, scenes and promises must not be empty")
    def refs(ids, target, label):
        for i in ids:
            if i not in target:
                error(f"{label}: unknown reference {i}")
        return [target[i] for i in dict.fromkeys(ids) if i in target]
    ranking = []
    for qid, q in questions.items():
        aud = refs(q.get("audience_evidence", []), sources, qid)
        if any(s.get("kind") != "audience" for s in aud):
            error(f"{qid}: non-audience evidence")
        origins = {s.get("origin") for s in aud if s.get("kind") == "audience" and s.get("origin")}
        if not origins:
            warnings.append(f"{qid}: editorial hypothesis, no audience evidence")
        factors = [q.get(k) for k in ("impact", "gap", "visual")]
        if any(type(x) is not int or not 1 <= x <= 3 for x in factors):
            error(f"{qid}: scores must be integers 1..3")
            continue
        ranking.append({"id": qid, "question": q.get("text"), "independent_origin_labels": len(origins),
                        "score": sum(factors) + min(3, len(origins)),
                        "evidence": "qualitative" if origins else "hypothesis"})
    for cid, c in claims.items():
        fact = refs(c.get("sources", []), sources, cid)
        if c.get("status") != "supported" or not fact or any(
                s.get("kind") != "fact" or s.get("verified") is not True or not s.get("url") for s in fact):
            error(f"{cid}: claim lacks reviewed factual support")
    coverage = {q: [] for q in questions}
    used_claims = set()
    order = {sid: n for n, sid in enumerate(scenes)}
    for sid, sc in scenes.items():
        for field in ("beat", "emotion", "visual", "narration"):
            if not str(sc.get(field, "")).strip():
                error(f"{sid}: missing {field}")
        for q in refs(sc.get("answers", []), questions, sid):
            coverage[q["id"]].append(sid)
        for c in refs(sc.get("claims", []), claims, sid):
            used_claims.add(c["id"])
    for qid, q in questions.items():
        if not coverage[qid]:
            if q.get("required"):
                error(f"{qid}: required question unanswered")
            elif not q.get("defer_reason"):
                warnings.append(f"{qid}: unanswered without defer reason")
    for pid, p in promises.items():
        due = p.get("due_scene")
        if due not in order:
            error(f"{pid}: unknown due scene")
            continue
        targets = refs(p.get("questions", []), questions, pid)
        if not targets:
            error(f"{pid}: no promised question")
        for q in targets:
            if not any(order[s] <= order[due] for s in coverage[q["id"]]):
                error(f"{pid}: promise for {q['id']} not answered by {due}")
    if set(claims) - used_claims:
        warnings.append("Unused claim records: " + ", ".join(sorted(set(claims)-used_claims)))
    return {"passed": not errors, "errors": errors, "warnings": warnings,
            "ranking": sorted(ranking, key=lambda x: (-x["score"], x["id"])),
            "coverage": coverage, "scene_count": len(scenes),
            "claim_count": len(claims), "promise_count": len(promises),
            "limitations": "Structural audit only; source validity, semantic answer quality, originality and retention require human review. Scores are editorial, not frequency estimates."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.packet.read_text(encoding="utf-8")))
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        result = {"passed": False, "errors": [f"Invalid packet: {e}"]}
    data = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(data + "\n", encoding="utf-8")
    print(data)
    return 0 if result["passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())

