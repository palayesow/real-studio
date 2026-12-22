"""Combine REAL Studio hook and illustration gates for new productions.

Existing archived episode-specific scripts are intentionally untouched.
Use at release of any new long video or short; both gates must pass.
"""
from studio.hook_gate import audit as audit_hook
from studio.illustration_gate import audit as audit_illustration

def audit(hook_manifest, pilot_path, shots, frames, fps=24):
    hook = audit_hook(hook_manifest, "pilot", pilot_path)
    illustration = audit_illustration(shots, frames, fps)
    return {"release_pass": hook["pilot_pass"] and illustration["release_pass"],
            "hook": hook, "illustration": illustration}
