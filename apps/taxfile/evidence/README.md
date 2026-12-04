# TaxFile evidence index

Approved baseline: PR #343 proposal at commit `2b473bf`. Runtime 1.6.0,
Core API 1.2.0, Mail 1.3.0.

| Workflow / requirement | Scope | Reference | Implemented sequence | Tests | Dependency result | Date report | Verdict / gap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Documents, draft, file, extension/amended, notices (GUI+MCP) | Required | Sign-in-only TurboTax/IRS states: justified N/A, see layout note | GUI views in `gui/` over shared run state | `npm test` (6 business tests), `app:verify` | n/a | Coverage script | Passed locally; screenshots pending review capture |
| Mail notifications (accepted/rejected/refund/notice/extension/amended) | Required | Mail receive contract `urn:pale:email-payload:1` | Event → exactly one recorded wire message | Business tests assert one Mail + precondition retry sends none | Real Mail via `app:verify --with examples/apps/mail` | n/a | Passed locally |
| Dataset 2025-01-01..2026-12-31 | Required | Nov 2026 help-page anchor, synthetic records | Per-filer seed bundles, public month reads | `node scripts/coverage.cjs` | n/a | 370 records read back, all 24 months for documents/returns | Passed locally |

## Layout comparison

Pairs tf-document-list, tf-return-draft, tf-file-review, tf-extension,
tf-amended-return, tf-notice-list reference sign-in-only product states with no
authorized demo access, so each pair is a justified N/A (omitted from both
lists) per the approved proposal; no reference screenshots are redistributed.
Implemented GUI is verified by loading through `runtime/web/server.cjs`.
