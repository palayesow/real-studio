"""Review a Short against the actual cut list supplied by the editor.

Cut frames are distinct from script beats and subtitle boundaries. This
checks the evidence, it does not infer emotions or detect cuts from pixels.
"""
from math import isfinite
from studio.hook_gate import SHORT_STAGES

DECISIONS = ("conserver", "resserrer", "recadrer", "changer_plan", "retour_humain")


def audit(data, frames, fps, digest):
    errors, sustained = [], []
    report = {"review_pass": False, "errors": errors, "long_shots": sustained}
    if not isinstance(data, dict):
        errors.append("short_review missing")
        return report
    if not digest or data.get("sha256") != digest:
        errors.append("short_review: review the current render again")
    if type(frames) is not int or frames <= 0 or type(fps) not in (int, float) or not isfinite(fps) or fps <= 0:
        errors.append("invalid frame count or rate")
        return report
    stages = data.get("stages")
    prev = -1
    for stage in SHORT_STAGES:
        beat = stages.get(stage) if isinstance(stages, dict) else None
        if not isinstance(beat, dict):
            errors.append(f"{stage}: missing stage")
            continue
        frame = beat.get("frame")
        if type(frame) is not int or not prev <= frame < frames or frame < 0:
            errors.append(f"{stage}: invalid or out-of-order frame")
        else:
            prev = frame
        if not _text(beat.get("observation")):
            errors.append(f"{stage}: missing observation")
    cuts = data.get("cuts")
    if (not isinstance(cuts, list) or not cuts or cuts[0] != 0
            or any(type(n) is not int or not 0 <= n < frames for n in cuts)
            or cuts != sorted(set(cuts))):
        errors.append("cuts: list visual starts once, in order, from frame 0")
        return report
    reviews = data.get("long_shots")
    if not isinstance(reviews, dict):
        reviews = {}
    for start, end in zip(cuts, cuts[1:] + [frames]):
        if end - start <= 3 * fps:
            continue
        evidence = reviews.get(str(start))
        if not isinstance(evidence, dict):
            evidence = {}
        ok = (evidence.get("decision") in DECISIONS and _text(evidence.get("reason"))
              and _text(evidence.get("effect")))
        sustained.append(dict(start_frame=start, end_frame=end, start_s=start/fps,
                              end_s=end/fps, duration_s=(end-start)/fps, reviewed=ok,
                              decision=evidence.get("decision")))
        if not ok:
            errors.append(f"frames {start}–{end}: review pacing and record effect, decision and reason")
    report["review_pass"] = not errors
    return report


def _text(value):
    return isinstance(value, str) and bool(value.strip())
