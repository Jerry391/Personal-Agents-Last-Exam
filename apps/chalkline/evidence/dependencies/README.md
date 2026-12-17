# Dependencies

Mail 1.3.0 is pinned; Calendar and Contacts are optional and not delivered
(see the App README). `mail-demo.cjs` publishes three Chalkline notices
(guest pass issued, freeze confirmed, registration confirmed) exactly as
the App produced them — recipient `person_ref:person-member-001` untouched —
through the Messaging router into a Mail account seeded for that person,
reads each Mail record back, then checks a duplicate retry (same request id
and message after commit returns the duplicate receipt, exactly one Mail
record) and a denied publish to an unknown person
(`recipient_unavailable`, nothing delivered). Output:
`mail-demo-output.json`. Run: `node evidence/dependencies/mail-demo.cjs`.
