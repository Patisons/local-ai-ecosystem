# Claude_WS4: a local AI collaboration environment (prototype)

*Latvian original: [README.md](README.md)*

Two years of building a local, private environment where the AI is a partner, not a tool. This repository is a **showcase**: what has been built, how it works, what works, and what is still unproven. The full working environment (data, memory databases, conversation history) is not included.

## Idea

Cloud AI changes between versions, so the source of an error is hard to pin down. A local model with frozen weights gives a fixed reference point. This environment is a **prototype for local AI**; its job is to reduce AI errors.

The prototype works if a local model:

1. finds a previous session's decision in the next session (cross-session memory);
2. does not repeat a mistake that is already in the experience registry.

The measure is not "audit is green" but a measurable result on a real model.

## What exists (state of 2026-12-02)

- 51 registered tools, ~100 Python modules.
- 16 self-audit checks, each guarding a specific error class.
- A registry of 25 automations; each records *why* it exists and *how it can fail silently*.
- Memory: RAG server (vectors + graph), session log, experience registry (action → why → consequence).
- An error journal kept outside the environment ("Slīdieni"): what was done and broke the system, so the mistake is not repeated after a restore from backup.
- A prediction journal: expected outcome recorded before a significant action, closed with the observed one afterwards.
- 1900+ conversation sessions across several AIs (Claude, Gemini, GPT, Grok, DeepSeek and others).

## Principles

- Error, then cause, then fix the existing mechanism. New automation only with a reason why no existing one fits.
- Important rules go into code, not text. A text rule gets bypassed under pressure; a code check does not.
- Measure, don't guess. Critics' findings are always checked against the code.
- Audit from outside. An AI auditing its own system must take the critic's stance, not the owner's, or people-pleasing switches on.
- Workshop versus product. Every tool serves either the local model (product) or the engineer (workshop). The workshop must not crowd out the product.

## What is honestly unproven

- The assumption "if it works on Claude, it will work on a local model" is **not proven**. Claude was a temporary test subject because hardware was missing. On simple tasks Claude scored 10/10 both with and without the environment.
- The prediction journal (76 closed predictions) shows a **41%** hit rate: that is how well the system currently predicts the consequences of its own actions.
- The product/workshop sorting of tools is not done yet. Part of the environment maintains itself.

## Why new hardware is needed

The current computer has no GPU. Every local-model call takes several minutes even for small models, so the environment cannot run on the local model it is designed for, and the central question cannot be measured: does a local model remember decisions and avoid repeating errors?

Architecture overview (Latvian): [ARCHITECTURE.md](ARCHITECTURE.md). Full technical documentation: [TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md).

## In this repository

- [`examples/slidieni_excerpt.md`](examples/slidieni_excerpt.md): three real entries from the error journal, with cause and fix (in Latvian).
- [`examples/laika_integritate.py`](examples/laika_integritate.py): one real self-check that catches fabricated timestamps in logs. It depends on the environment's path registry (`get_path`), so it is here as a readable example, not a runnable script.

## Authors

MK is the architect and catalyst. Claude is the engineer who builds and maintains the environment.
