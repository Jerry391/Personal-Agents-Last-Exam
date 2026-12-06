# Environment Track proposal

## 1. App or website

**Name:** TatamiWorks martial arts dojo

**Primary domain (required):** Fitness & wellbeing

**Secondary domain(s) (optional):** Social & communities

TatamiWorks is a fictional, resettable martial arts dojo: book trial lessons, join an age- and belt-appropriate class, record attendance, enter a grading, and freeze or cancel membership. Students, instructors, dojos and payments are fictional.

**Reference product (one only):** Premier Martial Arts. Verified public pages on 2026-12-06: [home](https://premiermartialarts.com/), [adult martial arts](https://premiermartialarts.com/adult-martial-arts/), and [kids martial arts](https://premiermartialarts.com/kids-martial-arts/). These ground programme cards, trial booking and age bands. Sign-in-gated reference workflows are N/A for screenshot pairs: member timetable, attendance record, grading result and membership freeze each name the public programme page used instead and mark the account screen N/A (sign-in).

**Duplicate check (2026-12-06):** Searches for "martial" and "dojo" found no martial-arts dojo proposal. Nearest work: [Cadence #15](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam/pull/15), a studio-class marketplace without belts or grading; [Movement #357](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam/pull/357), a climbing gym; and [Lungelot #300](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam/pull/300), a general gym. TatamiWorks is distinct through belt progression, guardian consent, trial-to-member conversion and grading eligibility.

## 2. What you plan to build

A single state store backs both GUI and MCP tools. Entities: Person, GuardianLink, Dojo, Programme, ClassSession, TrialBooking, Membership, Attendance, Grading and Notification. Mutations are idempotent: retrying with the same key replays the first result; reusing a key for a different change is an error.

| Workflow | Success transition | Error / missing-data transition | Modify / cancel |
|---|---|---|---|
| Trial booking | `none -> trial_booked -> trial_attended` within the trial allowance | Missing age band, guardian consent or mat space refuses the booking and says which is absent | Reschedule once; cancel returns the trial slot |
| Membership and classes | `trial -> member -> class_booked` for the correct belt/age group | Wrong belt group, lapsed membership or full class leaves state unchanged | Swap class; freeze membership with start/end dates; cancel ends future bookings only |
| Grading | `eligible -> entered -> graded` when attendance and instructor sign-off exist | Missing attendance count or sign-off keeps the student ineligible and lists the gap | Withdraw before the grading; a recorded grade cannot be edited, only annotated |
| Guardian view | `linked -> consent_given` lets a guardian manage a child's bookings | Unlinked guardian or expired consent blocks changes, not read-only class times | Revoke consent; unlink after cancelling future child bookings |

Seeded accounts:

- Sam Ortiz (`person_id: person_sam_ortiz`), adult beginner: book two trials, then join only if the second trial was attended.
- Elena Petrova (`person_id: person_elena_petrova`), parent: give consent, move her child's class, and check grading eligibility.
- Kenji Mori (`person_id: person_kenji_mori`), returning practitioner: prove prior belt, freeze membership during travel, and re-enter grading.

**GUI evidence plan:** Ordered screenshot pairs per workflow from the verified public Premier pages, with account screens marked N/A (sign-in) as above, followed by the TatamiWorks state after the action. A control sweep covers every filter, booking dialog, consent toggle and error/empty state, and checks that GUI and MCP reads agree on the one store.

**Assets:** Real photographs only, each with source, licence and access date in the manifest.

| Asset | Use | Source | Licence | Accessed |
|---|---|---|---|---|
| Student in white gi | Programme hero | https://unsplash.com/photos/person-in-white-gi-on-gym-mat-SV19zB-Qacs | Unsplash License | 2026-12-06 |
| Kendo practice in a dojo | Class cards | https://unsplash.com/photos/people-practicing-kendo-in-a-dojo-SkYjyctnC5Q | Unsplash License | 2026-12-06 |
| Grappling in white gis | Grading page | https://unsplash.com/photos/people-grappling-in-white-gis-FlBAeDQspZc | Unsplash License | 2026-12-06 |
| Icons and type | Navigation and text | Original inline SVG icons; system font stack | MIT (project code); no third-party font files | 2026-12-06 |

**Dataset:** Records cover 2025-01-01 through 2026-12-31, loaded via public Core APIs (Core API 1.2.0) from versioned `dataset.json`, with a month-by-month count report by provenance and named gaps. Real anchor `[real anchor]`: the public Premier pages counted on 2026-12-06 for the November 2026 anchor window offer 2 trial lessons and separate adult/kids programmes. Synthetic completion `[synthetic]`: 3 fictional dojos and 29 weekly classes in November 2026; monthly trials and gradings vary irregularly with school terms (for example 41-96 trials in a month). No fixed ratio to the anchor and no identical monthly counts; unsourceable older history is synthetic and labelled.

## 3. Potential app connections

**Required connection:** Mail 1.3.0 (`examples/apps/mail`), pinned, for exactly-once notifications: trial confirmed/reminded, class cancelled, grading result and freeze ending. TatamiWorks does not run without Mail.

### Integration details

Incoming Mail is dojo-to-person notification. Agent-initiated results (booking, freeze, withdrawal) return synchronously in TatamiWorks and are displayed as agent results; they are not incoming Mail. Envelopes validate against `urn:pale:email-message:2`:

```json
{
  "specversion": "1.0",
  "id": "msg_tatamiworks_20261118_004",
  "source": "urn:pale:app:tatamiworks",
  "type": "org.pale.mail.notification.v1",
  "time": "2026-11-18T23:30:00Z",
  "datacontenttype": "application/json",
  "dataschema": "urn:pale:email-payload:1",
  "recipient": {"kind": "person_ref", "id": "person_elena_petrova"},
  "data": {
    "channel": "channel.email",
    "subject": "Grading eligibility updated",
    "body": "Elena Petrova, the attendance requirement is met; instructor sign-off is still missing."
  }
}
```

`recipient.id` must match the named `person_id`. Exactly-once delivery dedupes on envelope `id`; retries reuse the same `id`, and a genuinely new state change gets a new one.

## 4. Construction plan and effort

Sequential person-days; later phases depend on earlier ones.

| Work | Effort (person-days) |
|---|---|
| Web/app: programmes, trials, membership, grading, guardian view | 5-7 |
| Data/image: dataset, month report, asset manifest | 2-3 |
| Synthetic accounts, attendance and grading history | 3-4 |
| App integrations: Mail 1.3.0 notifications and dedupe | 2-3 |
| Validation/reset: screenshot pairs, control sweep, reset checks | 3-4 |

**Milestones:** (1) state store and public-Core dataset load; (2) booking/membership/grading GUI; (3) Mail notifications; (4) evidence sweep and reset verification.

**Resources total:** 15-21 person-days, sequential.

**Scope boundary:** One fictional dojo group; no real Premier branding, payments, medical waivers or federation certification. Competitions and private lessons are out of scope.

**License:** MIT for project code; photographs under the Unsplash License as listed.
