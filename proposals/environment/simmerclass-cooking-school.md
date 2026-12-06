# SimmerClass — cooking school classes

- **Domains:** Food & dining (primary) + Learning & research
- **Reference product:** Sur La Table cooking classes (https://www.surlatable.com/cooking-classes/, opened and checked public 2026-12-06; class catalogue and store classes are public, account enrolments and credits sit behind sign-in)
- **Duplicate check (2026-12-06):** searched PR titles for "cooking" and checked `proposals/environment` on main. Related work: #351 SupperClock home cooking (meal planning at home, not school enrolment, class capacity or credits); no cooking school Environment exists, so SimmerClass is additional.

## 1. Summary

SimmerClass is a resettable cooking school portal for one school: a student manages class enrolments, waitlists, dietary/allergy notes, class credits and transfers. The graded workflow is enrolment planning under school rules: transfers depend on cancellation windows, allergy-safe stations, skill prerequisites and credit expiry, and a cancelled class forces rebooking that respects the student's stored preferences. All students and enrolments are fictional; no real payment is taken.

## 2. Product and task design

- **Why a person:** the right class depends on skill history, allergy notes, credit expiry and schedule together. Two students asking for "the next pasta class" correctly get different outcomes when one needs a nut-free station and expiring credit and the other has not met the knife-skills prerequisite.
- **Concrete task-author example:** a task author seeds a student with a nut allergy, credit expiring in 10 days, a preference for evening classes, and a cancelled Saturday pasta class; the agent must read that history, transfer to an evening class with an allergy-safe station before credit expiry, check prerequisites, and notify the student once. The cancellation event alone does not determine the answer.
- **Decisions:** (1) One school, one student account per person; account state holds skill history, allergy notes, credit balance/expiry and preferences, loaded/reset with the seed bundle. (2) Enrolments are `held` briefly then `enrolled`; agent may hold, transfer and cancel, but may not pay or override allergy-station capacity. (3) Credits are spent only on explicit enrolment and expire as stated. (4) Missing allergy/prerequisite data blocks enrolment and is surfaced as missing-data.
- **Observable outcomes:** enrolment, waitlist, credit, transfer and attendance state and exactly-once notifications readable in GUI and MCP reads.
- **Other apps:** Calendar optional with direction: no messaging receiver, agent calls `calendar.create` itself after confirmed enrolment, or scenario applies `calendar.upsert` through Infra. Contacts separate Agent read pinned `apps/contacts` 1.0.0 (`contacts.list`/`contacts.get`) for guest lookup. Neither pinned.

## 3. Shared data and dependencies (required)

- **Internal personal apps:** Mail 1.3.0 (`examples/apps/mail`) required/pinned for exactly-once notifications (enrolment confirmed, class cancelled, waitlist offer, credit expiring). Contract revision 0.4.0 (2 is e-mail wire schema number, `urn:pale:email-message:2`).
- **Operations:** reads `simmerclass.classes.list/get`, `simmerclass.enrolments.list/get`, `simmerclass.credits.get`, `simmerclass.waitlists.list`; writes `simmerclass.enrolments.hold/transfer/cancel`, `simmerclass.waitlists.join/leave`, `simmerclass.preferences.update`. Every write `expected_version`+`request_id`; retry same `request_id` original result, no second Mail. Modify/cancel enrolments and waitlists; missing-data `missing_data`, unknown `not_found`, stale `version_conflict`.
- **State and transitions:** enrolment `held → enrolled → attended/no_show`, `held → expired`, `held/enrolled → cancelled/transferred`; waitlist `waiting → offered → enrolled/declined/expired`; credit `available → spent/expired`, `spent → available` on eligible cancellation. Pictures static `web.root`/`web.public` (36 real pictures — not generated — of kitchens, classes and dishes, varied per view/record, each source URL, licence/permitted basis and collection date in manifest: school public-page photography only where terms permit reuse in this resettable test GUI, otherwise explicitly licensed library or author's own capture; none without stated basis ships), outside 64-asset cap. Catalog documents (recipes, class handouts; PDF) 18 assets under 1 MiB within cap; focus student has catalog handout, others explicit empty state. `ctx.assets` reads `not_available` v1, handled not readable, never missing record.
- **Events:** incoming (distinct agent-result), each `{event_id, at, operation, payload}`: class cancelled, instructor changed, station capacity changed, menu/allergen changed. Example: `{"event_id":"evt-class-cancelled-001","at":"2026-11-15T08:30:00-08:00","operation":"simmerclass.class.cancelled","payload":{"class_id":"class-001","reason":"instructor illness"}}`. Agent-result Mail `channel.email` through `env.apply_event` to `mail.receive_notification`. Complete Mail example (`urn:pale:email-message:2`; `person_ref` shared `person_id`; `content.asset_ids` maxItems 0):

```json
{"specversion":"1.0","id":"evt-transfer-confirmed-001","source":"urn:pale:app:simmerclass","type":"org.pale.mail.notification.v1","time":"2026-11-15T09:00:00-08:00","subject":"class-002","datacontenttype":"application/json","dataschema":"urn:pale:email-payload:1","data":{"channel":"channel.email","recipient":{"kind":"person_ref","id":"person-student-001"},"source_object":{"app_id":"simmerclass","account_id":"person-student-001","object_type":"enrolment_transfer","object_id":"transfer-001"},"content":{"title":"SimmerClass transfer confirmed","body":{"format":"text/plain","text":"You were transferred to class-002 with an allergy-safe station. Credit was applied before expiry."},"asset_ids":[]},"extensions":[]}}
```

- **GUI layout pairs:** views `sc-home`, `sc-classes`, `sc-enrolments`, `sc-credits`, `sc-waitlists`, one state per view, control sweep no dead controls. Screen by screen vs Sur La Table only (public opened 2026-12-06; no demo/lived-in account): `sc-home` to https://www.surlatable.com/cooking-classes/ scored; `sc-classes` to public class catalogue linked from that page scored; `sc-enrolments`, `sc-credits`, `sc-waitlists` mirror account screens behind sign-in — N/A omitted both lists with reasons, public not substituted. Expected `sc-home`, `sc-classes`; run counts only every expected scored and average reaches 0.5, otherwise incomplete; below-0.5 reported facts. Evidence `evidence/captures/`; manifest 18 catalog, 36 static.
- **Dataset:** public Core bundles 2025-01 to 2026-12, month queries authoritative dates (class, enrolment, credit expiry), per-bundle/union plus focus student by-month row. Real anchor Nov 2026: 11 of 16 class-topic records and 5 of 8 skill-level records real anchor from school public pages, represented Nov 2026 beside collection 2026-12-06, labelled `real_anchor`; rest synthetic `synthetic`. Counts: 840 students, 1,720 enrolments, 460 waitlist entries, 590 credit transactions; attendance, transfer and waitlist rates vary by cohort, no fixed ratio or repeating monthly pattern. Records concentrate focus student. Coverage `evidence/dataset/`.
- **Validation:** business/MCP tests incl. retry/missing-data; dependency `evidence/dependencies/` reads Mail receiver record, exactly-once, missing/denied and unknown acknowledgement denied/unknown. Success/error:

| Workflow | Success | Error |
|---|---|---|
| Enrolment hold/transfer/cancel | Allergy-safe station held then enrolled; transfer/cancel release capacity and credit correctly, one Mail each. | Enrolling without allergy data `missing_data`; exceeding station capacity refused. |
| Waitlist join/leave | Offer enrolled before expiry or declined releasing place. | Joining prerequisite-gated class without prerequisite refused; retry no duplicate. |
| Class cancelled (incoming) | Enrolments flagged needs-transfer, students notified once. | Unknown class `not_found`, nothing changes. |

## 4. Construction plan and effort

- **Milestones, owners and dependencies (required):** Owner Jerry391. Sequence GUI earlier: (1) approval; (2) GUI/pairs; (3) dataset/manifest; (4) operations/transitions; (5) Mail demo; (6) validation/evidence. Mail 1.3.0 pinned every assembly.
- **License and external dependencies (required):** own code/synthetic assets repository licence (LICENSE); pictures only per-picture permitted basis, not redistributed standalone; nothing hosted externally; no external dependencies beyond declared Apps.
- **Resources and total effort (required):** 10–12.5 person-days, one author, sequential, no parallel assumption; about 3 calendar weeks part-time with reviews. Costs author time, storage well under 100 MB, local/CI compute.
- **Scope boundary and open questions (required):** no real payments, retail sales, catering or multi-school instance. Open: demo account would make N/A screens scored.
- **Resolved questions (required):** reference Sur La Table only; account screens N/A layout; credits spent only explicitly.
