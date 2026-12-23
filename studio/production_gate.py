"""Combine REAL Studio hook and illustration gates for new productions.

Existing archived episode-specific scripts are intentionally untouched.
Use at release of any new long video or short; all applicable reviews must pass.
"""
from studio.hook_gate import audit as audit_hook
from studio.illustration_gate import audit as audit_illustration

from studio.short_review import audit as audit_short


def audit(hook_manifest, pilot_path, shots, frames, fps=24):
    hook = audit_hook(hook_manifest, "pilot", pilot_path)
    illustration = audit_illustration(shots, frames, fps)
    result = {"release_pass": hook["pilot_pass"] and illustration["release_pass"],
              "hook": hook, "illustration": illustration}
    if isinstance(hook_manifest, dict) and hook_manifest.get("format") == "short":
        review = hook_manifest.get("review")
        sha = review.get("pilot_sha256") if isinstance(review, dict) else None
        result["short_review"] = audit_short(hook_manifest.get("short_review"), frames, fps, sha)
        result["release_pass"] = result["release_pass"] and result["short_review"]["review_pass"]
    return result
