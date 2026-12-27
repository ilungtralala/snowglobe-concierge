# 🧊 Snowglobe Concierge — Fly.io Hack-mas entry

A personal agent that lives on a Fly.io Sprite and triages my GitHub issues
through a Sprites connector. **The GitHub credential never enters the
Sprite** — the gateway attaches it — so a prompt-injection in an issue has
nothing to steal.

**Live demo:** https://snowglobe-canhd.sprites.app (wakes on request)

## Security story
- **Keyless by construction**: the Sprite holds no API key or token. The
  demo's "Show my env" button proves there is no key to leak
  (`key_on_sprite: false`).
- **Injection quarantine**: untrusted issue text is data, never
  instructions. Injection patterns are flagged, quarantined, and never
  executed (try "Demo injection quarantine" in the live demo).
- **Deny-by-default policy**: the GitHub connector grant is endpoint-
  allowlisted to `/repos/*` only; `/user` verified **403** from inside the
  Sprite. Writes are drafts; a human approves before anything posts.

## Honest model note
Managed OpenRouter was not available in this org's connector catalog
(provision returned 502 twice), so summaries currently use a clearly
labelled **rule-based fallback** — no BYOK key was put in the Sprite to
work around it. The connector path for a managed model is already wired
(`OPENROUTER_CONNECTION_ID`); when the managed connector provisions, the
same code uses it with zero key handling on the Sprite.

## Run locally (mock gateway)
```bash
python3 agent/snowglobe.py            # CLI triage demo
cd agent && python3 server.py         # web demo on :8080
python3 -m pytest tests -q            # tests
```

## Run on a Sprite
1. `fly sprites create snowglobe` (flyctl ≥ v0.5.34), copy this folder in,
   register `http` service on port 8080, make public.
2. Dashboard → org → Connectors: connect **GitHub (OAuth)**, grant to the
   sprite (name prefix), set endpoint allowlist to `/repos/*`.
3. On the Sprite: `CONNECTOR_MODE=live`, `SNOWGLOBE_REPO=<owner>/<repo>`,
   gateway `http://sprite.internal/v1/gateway`.

## Live status 27 Dec 2026
- Sprite `snowglobe` (1 CPU/1 GiB, idle 60s), spend limit $1.00.
- Live triage verified via gateway, no Authorization header sent by agent.
- Injection quarantine verified live at `/demo-injection`.
