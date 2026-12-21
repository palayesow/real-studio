# REAL Audience Intelligence 2.0

Single shared editorial gate; restores the original V8 structural audit unchanged.
No paid calls, collection or publishing are performed.

## Workflow (mandatory editorial release checklist)
1. Freeze the question packet: qualitative audience evidence (comments, search, social), independent origin labels, hypotheses, priority and factual sources. Never interpret qualitative labels as frequency counts.
2. Plan story: scene answers, claims and hook promises; run `python -m storytelling.audience_intelligence packet.json`.
3. After every edit, create the review JSON for the exact final artifact. Record every question, complete/partial/absent, specific rationale and actual film timecode(s), channel and observed content. Guides and scripts are not film evidence.
4. Independent reviewer checks the actual full-resolution master, factual accuracy, semantic completeness, promise payoff and readability; record editor/reviewer approvals. Store the packet and reviewed baseline privately, not in a public repo.
5. Run `python -m storytelling.audience_release packet.json review.json --media final.mp4 --baseline previous-reviewed.json --output gate.json`. Omit baseline only for a first release; in subsequent versions retain the last independently reviewed coverage and compare before approval. ffprobe required. Exit 1 blocks publication; preview never authorizes release.
6. Follow Airport's separate `airport_v17/audience_gate.py` for measured retention and device QA. Do not confuse coverage with viewer behavior or call subjective scores audience analytics. Review storytelling, illustrations, originality, rights and packaging separately.

Threshold: all required questions complete, >=95% weighted across the entire frozen registry (1 complete, .5 partial, 0 absent). An optional gap needs a reason in the frozen plan. No silent removal or downgrading of previous answers. Separate guide coverage. 
The gate checks structure, hashes, evidence timestamps, review attestations and thresholds; it does not independently understand speech, evaluate factual accuracy or authenticate reviewer names. A release manager must enforce the gate and secure reviewed inputs: a CLI alone cannot stop manual YouTube uploads.

## Review JSON fields
- packet_sha256: `packet_digest(packet)`, canonical JSON SHA256; media: kind=final, version, sha256=file hash, duration_seconds
- coverage: list with id, status, reason, semantic_reviewed (boolean), evidence list with start/end seconds, medium=film, channel=voice|visual|both, observed, optional payoffs (list of promise IDs explicitly delivered in that excerpt)
- promise_deadlines_seconds: map promise IDs to approved editorial deadlines (in seconds)
- approval: editor, reviewer (different), approved boolean.
- Optional baseline: previous immutable, reviewed coverage JSON (same stable question IDs). Keep the history.

## Consolidation inventory
- Airport V8: original question registry + structural audit restored; 30/30 mapped in plan, not proof of final coverage.
- Airport V21: branch base; renderer, cuts, tracking and audience retention/device gate preserved. Post-edit QA on private preview finds 10 complete, 7 partial, 13 absent: 45% weighted. Final review still required.
- Hybrides V14: ten high-priority questions addressed in edited narrative after a review of 670 qualitative comments; this is not evidence that all answers are complete. Transfer practice: priority, timecodes, explicit omissions, distinguish guide from film.
- Hybrides V15/V16: local production archives exist; V16 contains fresh hook/bridge and inherited V15 chapters; no compatible reviewed coverage registry yet verified. Re-audit the actual last master before publication. No production assets copied into public repo.
- Toyota, F1, space: known separate projects, not yet verified as code present in this branch. Candidate modules: Toyota cutaway/x-ray, F1 visual QA, Mercure phrase-to-image audit. Import only after inspecting actual source, dependency and media licenses.
- Tests: `python -m unittest discover -s tests -p 'test_audience*.py'`. Tests use synthetic fixtures and mocked ffprobe for valid/invalid release cases; actual preview separately tested with ffprobe.
