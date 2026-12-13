#!/usr/bin/env python3
"""Generate 20 one-wedding VowPlan seed bundles + manifest.

Real anchor records: name, location, starting price, venue capacity, rating
and review count are copied from public Zola listing pages collected
2026-12-12 (scripts/zola-anchors.json, per-record source_url/collected_at).
Those records are labelled provenance="mixed": the listing facts are real,
the planning state around them (status, booked_at, shortlist notes) is
invented for the fictional couple. Every other record is invented with
realistic names/values and labelled provenance="synthetic"; no invented
record carries a source_url. Couples and guests are fictional people.

Anchor rotation: each bundle shortlists 8 of the 15 collected venues and
3 of the 6 collected vendors per category (18 of 30), rotated by bundle so
bundles do not repeat the same shortlist. The remaining 4 venues and
12 vendors per bundle are invented listings, also rotated.

Timing follows each wedding date (staggered Jul-Dec 2026): venue/vendor
bookings 9-15 months before, RSVPs in the 6 months before, budget lines
throughout planning, timeline due dates in the final 12 months.
booked_at is set only on booked/cancelled records.
Deterministic (seed 345).
"""
import json, os, random
from datetime import date, timedelta

ROOT = os.path.join(os.path.dirname(__file__), '..')
rng = random.Random(345)
ANCHORS = json.load(open(os.path.join(ROOT, 'scripts', 'zola-anchors.json')))
COLLECTED = ANCHORS['collected_at'] + 'T09:00:00-08:00'
CATS = ["photography", "catering", "florist", "music", "cake", "planner"]
CAT_LABEL = {"photography": "Photographer", "catering": "Caterer", "florist": "Florist",
             "music": "Band / DJ", "cake": "Cake & desserts", "planner": "Wedding planner"}

def iso(d, hour=9):
    tz = "-07:00" if 3 <= d.month <= 10 else "-08:00"
    return f"{d.isoformat()}T{hour:02d}:00:00{tz}"

def rec(id_, created, **kw):
    d = {"id": id_, "account_id": "couple-001", "created_at": created, "updated_at": created,
         "history": [{"at": created, "action": "seeded"}], "provenance": "synthetic", "version": 1}
    d.update(kw)
    return d

FAKE_VENUES = [
    ("Willow Creek Barn", "Snohomish, WA", 180, 6200), ("The Glasshouse at Fern Hollow", "Portland, OR", 140, 8400),
    ("Marigold Manor", "Charleston, SC", 220, 11800), ("Copperline Lodge", "Bend, OR", 160, 7300),
    ("The Atrium on Fifth", "Chicago, IL", 300, 9600), ("Juniper Ridge Estate", "Austin, TX", 200, 8900),
    ("Harborlight Pavilion", "San Diego, CA", 260, 12400), ("Stonebridge Farm", "Hudson, NY", 150, 6800),
    ("The Larkspur Conservatory", "Denver, CO", 120, 7900), ("Magnolia Court", "Savannah, GA", 190, 9100),
    ("Redwood Terrace", "Santa Cruz, CA", 170, 10500), ("The Foundry Loft", "Brooklyn, NY", 210, 13200),
]
FAKE_VENDORS = {
    "photography": [("June & Co. Photography", "Seattle, WA", 3400), ("Atlas Wedding Films", "Portland, OR", 4200),
                    ("Maren Ellis Photography", "Chicago, IL", 2900), ("Golden Hour Studio", "Austin, TX", 3100)],
    "catering": [("Ember & Oak Catering", "Seattle, WA", 6800), ("Saffron Table Co.", "San Francisco, CA", 8200),
                 ("The Rolling Skillet", "Nashville, TN", 3900), ("Verde Catering Group", "Denver, CO", 5400)],
    "florist": [("Wildstem Floral", "Seattle, WA", 2100), ("Petal & Post", "Portland, OR", 1600),
                ("Bloom Theory", "Los Angeles, CA", 2800), ("Fernwood Flowers", "Minneapolis, MN", 1400)],
    "music": [("The Night Owls Band", "Seattle, WA", 4600), ("DJ Marisol Vega", "Austin, TX", 1500),
              ("Harbor Strings Quartet", "Boston, MA", 2300), ("Velvet Groove Collective", "Chicago, IL", 5200)],
    "cake": [("Butter & Birch Bakery", "Seattle, WA", 720), ("The Sugar Atelier", "New York, NY", 1150),
             ("Honeycomb Cakes", "Denver, CO", 640), ("Miette Patisserie", "San Francisco, CA", 980)],
    "planner": [("Gathered Events Co.", "Seattle, WA", 3800), ("The Planning Parlour", "Charleston, SC", 4400),
                ("Northlight Weddings", "Minneapolis, MN", 3200), ("Casa Verde Events", "Phoenix, AZ", 3600)],
}
COUPLES = [("Alex Morgan", "Jordan Lee"), ("Maya Patel", "Sam Whitaker"), ("Elena Rossi", "David Kim"),
           ("Priya Nair", "Tom Becker"), ("Sofia Alvarez", "Ben Okafor"), ("Grace Liu", "Noah Fitzgerald"),
           ("Hannah Brooks", "Omar Haddad"), ("Isabelle Fournier", "Lucas Meyer"), ("Aisha Bello", "Ryan Doyle"),
           ("Clara Jensen", "Miguel Santos"), ("Nina Kowalski", "Ethan Wright"), ("Lena Fischer", "Arjun Mehta"),
           ("Rosa Delgado", "Felix Braun"), ("Yuki Tanaka", "Oliver Grant"), ("Fatima Noor", "Henry Walsh"),
           ("Julia Novak", "Marco Bianchi"), ("Amara Osei", "Victor Lindqvist"), ("Tessa Moore", "Ivan Petrov"),
           ("Leah Goldstein", "Carlos Mendez"), ("Freya Nielsen", "Adam Novak")]
FIRST = ["Emma", "Liam", "Olivia", "Noah", "Ava", "Mason", "Sophia", "Lucas", "Mia", "Ethan", "Isabella", "James",
         "Charlotte", "Benjamin", "Amelia", "Henry", "Harper", "Jack", "Evelyn", "Owen", "Abigail", "Leo", "Ella",
         "Scarlett", "Hugo", "Grace", "Felix", "Chloe", "Oscar", "Lily", "Max", "Zoe", "Sam", "Nora",
         "Eli", "Ruby", "Ivy", "Luke", "Maya", "Ezra", "Luna", "Caleb", "Aria", "Jonas", "Freya", "Silas", "Mila"]
LAST = ["Smith", "Johnson", "Brown", "Taylor", "Miller", "Davis", "Garcia", "Wilson", "Moore", "Anderson",
        "Thomas", "Jackson", "White", "Harris", "Martin", "Clark", "Lewis", "Walker", "Hall", "Allen",
        "Young", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Adams", "Baker", "Nelson",
        "Carter", "Mitchell", "Perez", "Roberts", "Turner", "Phillips", "Campbell", "Parker", "Evans", "Edwards"]
BUDGET_ITEMS = [("venue", "Venue rental"), ("catering", "Catering and bar"), ("photography", "Photography package"),
                ("florist", "Flowers and decor"), ("music", "Band / DJ"), ("cake", "Wedding cake"),
                ("attire", "Attire and alterations"), ("rings", "Rings"), ("stationery", "Invitations and signage"),
                ("transport", "Guest shuttle"), ("planner", "Planner fee"), ("honeymoon", "Honeymoon deposit")]
TIMELINE = ["Book the venue", "Hire the photographer", "Order invitations", "Finalise the menu tasting",
            "Book the florist", "Order the cake", "Confirm the band set list", "Apply for the marriage licence",
            "Final headcount to caterer", "Rehearsal dinner reservation", "Seating chart draft",
            "Confirm day-of timeline", "Pick up rings", "Final dress fitting", "Welcome bags for out-of-town guests",
            "Confirm vendor arrival times", "Weather backup plan", "Thank-you note stationery"]
CHECKLIST = ["Set the overall budget", "Draft the guest list", "Tour shortlisted venues", "Choose the wedding party",
             "Register for gifts", "Book hair and makeup trial", "Plan the ceremony readings", "Choose table linens",
             "Arrange hotel room block", "Book rehearsal venue", "Write vows", "Plan the first-dance song",
             "Order favours", "Confirm officiant", "Schedule engagement photos", "Choose wedding website theme"]

def price_note(a):
    pp = a.get('starting_price_per_person')
    if pp and a['category'] in ('cake', 'catering'):
        return f"Starts at ${a['starting_price']:,} (${pp} per person on Zola)"
    return f"Starts at ${a['starting_price']:,} on Zola"

def anchor_venue(a, idx, created):
    return rec(f"venue-{idx+1:03d}", created, name=a['name'], status="available",
               location=a['location'], capacity=a['max_capacity'], min_capacity=a.get('min_capacity'),
               price_cents=a['starting_price'] * 100, price_note=price_note(a),
               rating=a.get('rating'), reviews=a.get('reviews'),
               prepared_confirmation_id=None, hold_expires_at=None, booked_at=None,
               contract_asset_id=f"venue-contract-{idx+1:03d}", picture=f"venue-{idx+1:02d}.jpg",
               source_url=a['url'], collected_at=COLLECTED, provenance="mixed",
               real_fields=["name", "location", "price_cents", "capacity", "rating", "reviews"])

def fake_venue(v, idx, created):
    name, loc, cap, price = v
    return rec(f"venue-{idx+1:03d}", created, name=name, status="available", location=loc,
               capacity=cap, min_capacity=None, price_cents=price * 100,
               price_note=f"Starts at ${price:,}", rating=None, reviews=None,
               prepared_confirmation_id=None, hold_expires_at=None, booked_at=None,
               contract_asset_id=f"venue-contract-{idx+1:03d}", picture=f"venue-{idx+1:02d}.jpg",
               source_url=None, collected_at=None, provenance="synthetic")

def anchor_vendor(a, created):
    return rec("vendor-000", created, name=a['name'], category=a['category'],
               category_label=CAT_LABEL[a['category']], status="available", location=a['location'],
               price_cents=a['starting_price'] * 100, price_note=price_note(a),
               rating=a.get('rating'), reviews=a.get('reviews'),
               prepared_confirmation_id=None, booked_at=None, contract_asset_id=None,
               picture=None, source_url=a['url'], collected_at=COLLECTED, provenance="mixed",
               real_fields=["name", "location", "price_cents", "rating", "reviews"])

def fake_vendor(cat, v, created):
    name, loc, price = v
    return rec("vendor-000", created, name=name, category=cat, category_label=CAT_LABEL[cat],
               status="available", location=loc, price_cents=price * 100,
               price_note=f"Starts at ${price:,}", rating=None, reviews=None,
               prepared_confirmation_id=None, booked_at=None, contract_asset_id=None,
               picture=None, source_url=None, collected_at=None, provenance="synthetic")

guest_counts = [52, 58, 64, 49, 61, 55, 67, 53, 59, 62, 50, 57, 65, 54, 60, 51, 63, 56, 58, 66]
wedding_dates = [date(2026, 12, 12), date(2026, 7, 18), date(2026, 9, 5), date(2026, 10, 3), date(2026, 8, 15),
                 date(2026, 11, 7), date(2026, 7, 25), date(2026, 9, 19), date(2026, 10, 17), date(2026, 8, 29),
                 date(2026, 11, 21), date(2026, 7, 11), date(2026, 9, 26), date(2026, 10, 24), date(2026, 8, 8),
                 date(2026, 12, 5), date(2026, 9, 12), date(2026, 10, 10), date(2026, 8, 22), date(2026, 11, 14)]

tot_g = tot_r = 0
bundles = []
os.makedirs(os.path.join(ROOT, 'dataset', 'seeds'), exist_ok=True)
for b in range(20):
    wid = f"wedding-{b+1:03d}"
    wdate = wedding_dates[b]
    couple = COUPLES[b]
    plan_start = wdate - timedelta(days=rng.randint(430, 470))
    created0 = iso(plan_start)
    pool = ANCHORS['venues']
    venues = [anchor_venue(pool[(b * 3 + i) % len(pool)], i, iso(plan_start + timedelta(days=rng.randint(0, 40))))
              for i in range(8)]
    venues += [fake_venue(FAKE_VENUES[(b * 2 + i) % len(FAKE_VENUES)], 8 + i,
                          iso(plan_start + timedelta(days=rng.randint(0, 40)))) for i in range(4)]
    rng.shuffle(venues)
    for i, v in enumerate(venues):
        v['id'] = f"venue-{i+1:03d}"
        v['contract_asset_id'] = f"venue-contract-{i+1:03d}"
        v['picture'] = f"venue-{i+1:02d}.jpg"
    vendors = []
    for cat in CATS:
        rows = [anchor_vendor(ANCHORS[cat][(b + i) % 6], iso(plan_start + timedelta(days=rng.randint(20, 120))))
                for i in range(3)]
        rows += [fake_vendor(cat, FAKE_VENDORS[cat][(b + i) % 4], iso(plan_start + timedelta(days=rng.randint(20, 120))))
                 for i in range(2)]
        rng.shuffle(rows)
        for j, v in enumerate(rows):
            v['picture'] = f"{cat}-{j+1:02d}.jpg"
        vendors += rows
    rng.shuffle(vendors)
    for i, v in enumerate(vendors):
        v['id'] = f"vendor-{i+1:03d}"
        v['contract_asset_id'] = f"vendor-contract-{i+1:03d}" if i < 12 else None
    bookings, prepared = [], []
    def book(target, ttype, when):
        target['status'] = 'booked'
        target['booked_at'] = iso(when)
        bk = rec(f"booking-{len(bookings)+1:03d}", iso(when), wedding_id=wid, target_type=ttype,
                 target_id=target['id'], prepared_confirmation_id=None, status='booked',
                 amount_cents=target['price_cents'], booked_at=iso(when),
                 cancelled_at=None, cancel_reason=None)
        bookings.append(bk)
        return bk
    booked_venue = None
    if b == 0:
        booked_venue = next(v for v in venues if v['provenance'] == 'synthetic')
        book(booked_venue, 'venue', wdate - timedelta(days=392))
        lead = next(v for v in venues if v['provenance'] == 'mixed')
        pc = rec("prepared-001", "2026-11-12T09:00:00-08:00", wedding_id=wid, target_type='venue',
                 target_id=lead['id'], status='prepared', version=1, amount_cents=lead['price_cents'],
                 prepared_at="2026-11-12T09:00:00-08:00", expires_at="2026-11-22T09:00:00-08:00",
                 terms={"amount_cents": lead['price_cents'], "date": iso(wdate, 16),
                        "location": lead['location'], "capacity": lead['capacity']})
        prepared.append(pc)
        lead['status'] = 'prepared_confirmation'
        lead['prepared_confirmation_id'] = pc['id']
        lead['prepared_terms'] = pc['terms']
        lead['hold_expires_at'] = pc['expires_at']
    else:
        booked_venue = rng.choice(venues)
        book(booked_venue, 'venue', wdate - timedelta(days=rng.randint(270, 450)))
    held = rng.choice([v for v in venues if v['status'] == 'available'])
    if b % 3 != 2 and wdate > date(2026, 12, 6):
        held['status'] = 'held'
        held['hold_expires_at'] = iso(date(2026, 11, 15) + timedelta(days=rng.randint(3, 18)))
    booked_vendors = []
    for cat in CATS:
        if rng.random() < 0.72:
            v = rng.choice([x for x in vendors if x['category'] == cat])
            book(v, 'vendor', wdate - timedelta(days=rng.randint(180, 420)))
            booked_vendors.append(v)
    if b == 0:
        cand = next(v for v in vendors if v['status'] == 'available' and v['provenance'] == 'mixed')
        pc = rec("prepared-002", "2026-11-13T09:00:00-08:00", wedding_id=wid, target_type='vendor',
                 target_id=cand['id'], status='prepared', version=1, amount_cents=cand['price_cents'],
                 prepared_at="2026-11-13T09:00:00-08:00", expires_at="2026-11-23T09:00:00-08:00",
                 terms={"amount_cents": cand['price_cents'], "date": iso(wdate, 16),
                        "location": cand['location'], "category": cand['category_label']})
        prepared.append(pc)
        cand['status'] = 'prepared_confirmation'
        cand['prepared_confirmation_id'] = pc['id']
        cand['prepared_terms'] = pc['terms']
    n = guest_counts[b]
    rsvp_rate = rng.uniform(0.55, 0.85)
    guests, used_names = [], set()
    for i in range(n):
        while True:
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
            if name not in used_names:
                used_names.add(name)
                break
        invited = wdate - timedelta(days=rng.randint(105, 175))
        responded = rng.random() < rsvp_rate
        attending = responded and rng.random() < 0.8
        rsvp_day = max(wdate - timedelta(days=175),
                       min(wdate - timedelta(days=rng.randint(14, 45)),
                           invited + timedelta(days=rng.randint(7, 90)))) if responded else None
        diet = rng.choices([None, "vegetarian", "vegan", "gluten-free", "nut allergy", "halal", "kosher"],
                           weights=[55, 14, 7, 9, 5, 5, 5])[0]
        guests.append(rec(f"guest-{i+1:03d}", iso(invited), wedding_id=wid, name=name,
                          person_id=f"person-guest-{b+1:03d}-{i+1:03d}",
                          household=f"{name.split()[-1]} household",
                          status="rsvp_attending" if attending else "rsvp_declined" if responded else "invited",
                          rsvp_status="attending" if attending else "declined" if responded else "pending",
                          dietary_needs=diet, meal=diet, invited_at=iso(invited),
                          rsvp_at=iso(rsvp_day) if rsvp_day else None,
                          responded_at=iso(rsvp_day) if rsvp_day else None))
    tot_g += n
    tot_r += sum(1 for g in guests if g['rsvp_at'])
    budget = []
    items = BUDGET_ITEMS[:]
    rng.shuffle(items)
    for i, (cat, label) in enumerate(items[:rng.randint(9, 12)]):
        ranges = {'venue': (3500, 14000), 'catering': (4000, 11000), 'photography': (1800, 4500),
                  'florist': (900, 3200), 'music': (900, 4200), 'cake': (350, 1100),
                  'attire': (700, 3200), 'rings': (600, 3800), 'stationery': (250, 900),
                  'transport': (400, 1400), 'planner': (1500, 4500), 'honeymoon': (1200, 5000)}
        lo, hi = ranges[cat]
        planned = int(rng.uniform(lo, hi)) * 100
        if cat == 'venue' and booked_venue:
            planned = booked_venue['price_cents']
        status = rng.choices(["planned", "committed", "released"], weights=[45, 45, 10])[0]
        committed = planned if status == 'committed' else 0
        if status == 'committed' and rng.random() < 0.18:
            committed = int(planned * rng.uniform(1.03, 1.22))
        recorded = plan_start + timedelta(days=rng.randint(0, max(30, (wdate - plan_start).days - 20)))
        budget.append(rec(f"budget-{i+1:03d}", iso(recorded), wedding_id=wid, category=cat, name=label,
                          status=status, planned_cents=planned,
                          estimated_cents=int(planned * rng.uniform(0.9, 1.1)),
                          committed_cents=committed, actual_cents=None,
                          overrun=committed > planned, recorded_at=iso(recorded),
                          due_at=iso(recorded + timedelta(days=rng.randint(14, 90))), booking_id=None))
    timeline = []
    labels = TIMELINE[:]
    rng.shuffle(labels)
    for i, label in enumerate(labels[:rng.randint(12, 16)]):
        due = wdate - timedelta(days=rng.randint(3, 340))
        timeline.append(rec(f"timeline-{i+1:03d}", iso(due - timedelta(days=30)), wedding_id=wid,
                            name=label, status=rng.choices(["pending", "done"], weights=[55, 45])[0],
                            due_date=iso(due), starts_at=iso(due), ends_at=iso(due, 10),
                            location=booked_venue['name'] if booked_venue else None, vendor_id=None))
    for v in booked_vendors:
        due = wdate - timedelta(days=rng.randint(7, 60))
        timeline.append(rec(f"timeline-{len(timeline)+1:03d}", iso(due - timedelta(days=45)), wedding_id=wid,
                            name=f"Confirm final details with {v['name']}", status="pending",
                            due_date=iso(due), starts_at=iso(due), ends_at=iso(due, 10),
                            location=v['location'], vendor_id=v['id']))
    checklist = []
    labels = CHECKLIST[:]
    rng.shuffle(labels)
    for i, label in enumerate(labels[:rng.randint(10, 14)]):
        due = plan_start + timedelta(days=rng.randint(10, max(40, (wdate - plan_start).days - 10)))
        done = rng.random() < 0.5
        checklist.append(rec(f"task-{i+1:03d}", iso(due - timedelta(days=14)), wedding_id=wid, name=label,
                             status="done" if done else "open", due_at=iso(due),
                             completed_at=iso(due - timedelta(days=rng.randint(0, 6))) if done else None))
    seed = {"account_id": "couple-001", "owner_person_id": "person-couple-001",
            "wedding": {"id": wid, "timezone": "America/Los_Angeles", "provenance": "synthetic"},
            "weddings": [rec(wid, created0, name=f"{couple[0].split()[0]} & {couple[1].split()[0]}'s wedding",
                             status="planning", wedding_date=iso(wdate, 16), couple_names=list(couple),
                             location=booked_venue['location'] if booked_venue else None,
                             guest_count=n, rsvp_deadline=iso(wdate - timedelta(days=30)))],
            "venues": venues, "vendors": vendors, "guests": guests, "budget_items": budget,
            "checklist_items": checklist, "timeline_items": timeline,
            "prepared_confirmations": prepared, "bookings": bookings, "notifications": []}
    with open(os.path.join(ROOT, 'dataset', 'seeds', wid + '.json'), 'w') as f:
        json.dump(seed, f, indent=1)
    bundles.append({"seed": f"dataset/seeds/{wid}.json", "wedding_date": wdate.isoformat(),
                    "guests": n, "rsvps": sum(1 for g in guests if g['rsvp_at'])})
    if b == 0:
        default_records = sum(len(seed[k]) for k in
                              ["weddings", "venues", "vendors", "guests", "budget_items",
                               "checklist_items", "timeline_items", "prepared_confirmations",
                               "bookings", "notifications"])

manifest = {"dataset_id": "vowplan-evaluation",
            "provenance": "Fictional couples/guests. Per bundle 8/12 venues and 18/30 vendors are mixed "
                          "anchor records: name/location/starting price/capacity/rating copied from public "
                          "Zola listings collected 2026-12-12 (source_url/collected_at/real_fields per record, "
                          "pool in scripts/zola-anchors.json, rotated per bundle); planning state invented. "
                          "Remaining records invented with realistic names/values, provenance synthetic, no source_url.",
            "coverage": "2025-01-01 through 2026-12-31; authoritative fields venues/vendors booked_at "
                        "(booked records only), guests rsvp_at, budget recorded_at, timeline due_date; "
                        "bookings 9-15 months before each wedding, RSVPs in the 6 months before",
            "couples": 20, "venues_per_bundle": 12, "vendors_per_bundle": 30,
            "anchor_venues_per_bundle": 8, "anchor_vendors_per_bundle": 18,
            "guests_total": tot_g, "rsvps_total": tot_r, "bundles": bundles,
            "generator": "scripts/generate-dataset.py seed 345"}
with open(os.path.join(ROOT, 'dataset', 'manifest.json'), 'w') as f:
    json.dump(manifest, f, indent=1)
ds_path = os.path.join(ROOT, 'contribution', 'dataset.json')
ds = json.load(open(ds_path))
ds['expected_counts'] = {"records": default_records, "assets": 24}
with open(ds_path, 'w') as f:
    json.dump(ds, f, indent=2)
print(tot_g, tot_r, 'default seed records', default_records)
