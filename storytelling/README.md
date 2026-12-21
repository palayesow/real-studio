# REAL Audience Intelligence 1.0

A zero-dependency preproduction gate for REAL Studio. No network or paid API calls.
It separates **audience evidence** (comments, search questions, forum themes) from
**factual evidence** (reviewed sources) and ranks questions with explicit editorial
scores (impact, gap, visual potential, each 1–3, plus up to three distinct origin labels).
Origin labels are manually assigned; they are not statistically independent samples.
Likes are neither votes for a question nor search frequencies.

## Run
From repository root:
```bash
python -m unittest discover -s tests -p test_audience_intelligence.py
python storytelling/audience_intelligence.py private_episode.json --output audit.json
```

## Input packet
JSON arrays: sources, questions, claims, scenes (in narrative order), promises.
Every item has a unique string id.
- sources: kind audience/fact, origin (source family), url; fact sources need verified: true, assigned by editor; optional notes.
- questions: text, audience_evidence (source IDs), impact/gap/visual (integers 1–3), required (boolean), optional defer_reason.
- claims: text, sources (fact IDs), status supported/needs_review.
- scenes: beat, emotion, visual, narration, answers (question IDs), claims (claim IDs).
- promises: questions (question IDs), due_scene (scene ID).
See tests for a minimal synthetic packet. Never publish private audience data or unpublished scripts in the public repository.

## Editorial workflow
Collect and deduplicate evidence; mark hypotheses; verify claims against primary sources;
choose one dramatic throughline; map questions to causal scenes; define hook payoffs and
deadlines; write narration and visual proof in tandem; run gate; manually review facts,
semantic matches, pacing, source licensing, and originality; then render.
A successful audit means references and coverage are structurally consistent, not
that the story is true, the audience representative, or retention guaranteed.
No UI, scraping, automated semantic verification or paid calls are included in v1.
