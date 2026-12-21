"""REAL Audience Intelligence 2.0: reviewed post-edit coverage gate.

The gate validates explicit semantic review evidence, not meaning automatically.
Run with the exact final media and trusted, versioned editorial packet.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from storytelling.audience_intelligence import audit

SCORES = {"complete": 1, "partial": .5, "absent": 0}
MIN_COVERAGE = .95

def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def packet_digest(packet):
    return hashlib.sha256(json.dumps(packet, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()

def gate(packet, review, media_path=None, baseline=None):
    errors = []
    def index(rows, name):
        result = {}
        for row in rows:
            key = row.get("id")
            if not isinstance(key, str) or not key or key in result:
                errors.append(f"{name}: duplicate or invalid ID {key!r}")
            else:
                result[key] = row
        return result
    def nonempty(v):
        return isinstance(v, str) and bool(v.strip())
    def number(v):
        return type(v) in (int, float) and math.isfinite(v)
    plan = audit(packet)
    if not plan["passed"]:
        errors.extend("plan: " + x for x in plan["errors"])
    questions = index(packet["questions"], "questions")
    rows = index(review.get("coverage", []), "coverage")
    media = review.get("media", {})
    duration = media.get("duration_seconds")
    duration_ok = number(duration) and duration > 0
    if not duration_ok:
        errors.append("invalid media duration")
    if review.get("packet_sha256") != packet_digest(packet):
        errors.append("review not bound to the current question packet")
    if not nonempty(media.get("version")):
        errors.append("media version missing")
    if media.get("kind") != "final":
        errors.append("preview cannot authorize final release")
    if not media_path or not Path(media_path).is_file():
        errors.append("exact final media file required")
    elif media.get("sha256") != digest(media_path):
        errors.append("media hash mismatch: review is stale or wrong file")
    # Verify actual duration, not just manifest. ffprobe is a release dependency.
    if media_path and Path(media_path).is_file() and duration_ok:
        import subprocess
        try:
            probe = subprocess.check_output(["ffprobe","-v","error","-show_entries",
                "format=duration","-of","default=noprint_wrappers=1:nokey=1",
                str(media_path)], text=True, timeout=30)
            if abs(float(probe.strip())-duration) > .25:
                errors.append("media duration mismatch")
        except (OSError, ValueError, subprocess.SubprocessError):
            errors.append("could not verify actual media duration")
    if set(rows) - set(questions):
        errors.append("unknown coverage IDs: " + ", ".join(sorted(set(rows)-set(questions))))
    scores, qualifying = {}, {}
    for qid, q in questions.items():
        row = rows.get(qid, {})
        status = row.get("status", "absent")
        if qid not in rows:
            errors.append(f"{qid}: missing review")
        if status not in SCORES:
            errors.append(f"{qid}: invalid status")
            status = "absent"
        scores[qid] = SCORES[status]
        evidence = row.get("evidence", [])
        accepted = []
        for ev in evidence:
            start, end = ev.get("start"), ev.get("end")
            if (ev.get("medium") != "film" or not duration_ok or
                not number(start) or not number(end) or not 0 <= start < end <= duration or
                not nonempty(ev.get("observed")) or ev.get("channel") not in
                ("voice", "visual", "both")):
                errors.append(f"{qid}: invalid film evidence")
                continue
            accepted.append(ev)
        qualifying[qid] = accepted
        if status != "absent" and not accepted:
            errors.append(f"{qid}: no actual film evidence")
            scores[qid] = 0
        if not nonempty(row.get("reason")):
            errors.append(f"{qid}: missing semantic rationale")
        if status != "absent" and row.get("semantic_reviewed") is not True:
            errors.append(f"{qid}: semantic review required")
        if q.get("required") and (status != "complete" or not accepted):
            errors.append(f"{qid}: required question not fully answered")
        if status != "complete" and not q.get("required") and not nonempty(q.get("defer_reason")):
            errors.append(f"{qid}: nonrequired gap lacks approved plan reason")
    # Promise deadlines: reviewed timestamps, not guessed from the planned scene IDs.
    deadlines = review.get("promise_deadlines_seconds", {})
    for p in packet["promises"]:
        due = deadlines.get(p["id"])
        if not duration_ok or not number(due) or not 0 < due <= duration:
            errors.append(f"{p['id']}: missing valid film deadline")
            continue
        for qid in p["questions"]:
            # Explicitly attest that this particular excerpt delivers the promised payoff.
            if not any(ev["end"] <= due and p["id"] in ev.get("payoffs", [])
                       for ev in qualifying.get(qid, [])):
                errors.append(f"{p['id']}: payoff {qid} not verified before deadline")
    coverage = sum(scores.values()) / max(1, len(questions))
    if coverage < MIN_COVERAGE:
        errors.append(f"coverage {coverage:.1%} below {MIN_COVERAGE:.0%}")
    if baseline is not None:
        prior = index(baseline.get("coverage", []), "baseline")
        for qid, old in prior.items():
            if qid not in questions or scores.get(qid, 0) < SCORES.get(old.get("status"), 0):
                errors.append(f"{qid}: regression against frozen baseline")
    approval = review.get("approval", {})
    editor, reviewer = approval.get("editor"), approval.get("reviewer")
    if not all(map(nonempty, (editor, reviewer))) or editor == reviewer or approval.get("approved") is not True:
        errors.append("independent editorial approval missing")
    return {"passed": not errors, "errors": errors, "coverage": coverage,
            "counts": {k: sum(v == score for v in scores.values()) for k, score in SCORES.items()},
            "question_count": len(questions),
            "limitations": "Evidence is manually assessed; no automated semantic or factual guarantee. Coverage is editorial, not retention."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("packet", type=Path)
    p.add_argument("review", type=Path)
    p.add_argument("--media", type=Path, required=True)
    p.add_argument("--baseline", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    try:
        read = lambda p: json.loads(p.read_text(encoding="utf-8"))
        result = gate(read(a.packet), read(a.review), a.media, read(a.baseline) if a.baseline else None)
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as e:
        result = {"passed": False, "errors": [f"Invalid input: {e}"]}
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if a.output: a.output.write_text(output+"\n",encoding="utf-8")
    print(output)
    return 0 if result["passed"] else 1

if __name__ == "__main__": raise SystemExit(main())
