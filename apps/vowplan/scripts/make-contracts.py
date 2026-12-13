#!/usr/bin/env python3
"""Generate the 24 one-page contract PDFs from the default seed records and
refresh contribution/assets.catalog.json (subjects, integrity, alt text)."""
import json, hashlib, os, pathlib, textwrap
ROOT = pathlib.Path('/home/hatch/workspace/pale/vowplan-impl/repo/apps/vowplan')
seed = json.load(open(ROOT / 'dataset/seeds/wedding-001.json'))
wedding = seed['weddings'][0]

def esc(s):
    return str(s).replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

def pdf(lines):
    content = ['BT', '/F1 17 Tf', '56 742 Td', f'({esc(lines[0])}) Tj']
    y = 742
    for i, line in enumerate(lines[1:]):
        size = 12 if line.startswith('## ') else 10.5
        text = line[3:] if line.startswith('## ') else line
        step = 26 if line.startswith('## ') else 17
        y -= step
        content.append(f'/F1 {size} Tf 56 {y} Td' if i == 0 else f'0 {-step} Td /F1 {size} Tf')
        # Td is relative; rebuild with absolute positioning instead
        content[-1] = f'1 0 0 1 56 {y} Tm /F1 {size} Tf'
        content.append(f'({esc(text)}) Tj')
    content.append('ET')
    stream = '\n'.join(content).encode('latin-1', 'replace')
    objs = []
    objs.append(b'<< /Type /Catalog /Pages 2 0 R >>')
    objs.append(b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>')
    objs.append(b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] '
                b'/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>')
    objs.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    objs.append(b'<< /Length ' + str(len(stream)).encode() + b' >>\nstream\n' + stream + b'\nendstream')
    out = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f'{i} 0 obj\n'.encode() + body + b'\nendobj\n'
    xref = len(out)
    out += f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode()
    for off in offsets:
        out += f'{off:010d} 00000 n \n'.encode()
    out += (f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n').encode()
    return bytes(out)

def money(cents):
    return f"${cents/100:,.2f}"

def contract_lines(kind, r):
    couple = ' & '.join(wedding['couple_names'])
    date = wedding['wedding_date'][:10]
    lines = [f"{'Venue' if kind=='venue' else 'Vendor'} contract — {r['name']}",
             '## Parties and date',
             f"Couple: {couple}",
             f"{'Venue' if kind=='venue' else 'Vendor'}: {r['name']}" +
             (f" ({r['category_label']})" if kind == 'vendor' else ''),
             f"Location: {r.get('location') or 'To be confirmed'}",
             f"Wedding date: {date}",
             '## Price and terms',
             f"Starting price on the listing: {money(r['price_cents'])}" +
             (f" — {r['price_note']}" if r.get('price_note') else ''),
             ]
    if kind == 'venue' and r.get('capacity'):
        lines.append(f"Capacity: up to {r['capacity']} guests")
    lines += [
        'A booking is created only when the couple confirms the exact prepared',
        'terms (amount and date) in VowPlan; preparing terms alone books nothing.',
        'The confirmed amount is committed in the couple budget ledger.',
        'Cancellation releases the budget commitment and marks the related',
        'timeline item for review so a replacement can be arranged.',
        '## Listing source',
    ]
    if r.get('source_url'):
        lines += textwrap.wrap(f"Listing facts (name, location, starting price"
                               + (', capacity' if kind == 'venue' else '') +
                               f") from {r['source_url']} collected {r['collected_at'][:10]}.", 78)
    else:
        lines.append('Invented listing in the VowPlan evaluation dataset; no external source.')
    lines += ['## Status in VowPlan', f"Current planning status: {r['status'].replace('_', ' ')}",
              '', 'This document records the in-environment terms for review;',
              'it is not a signed external contract and no payment is taken.']
    return lines

catalog = json.load(open(ROOT / 'contribution/assets.catalog.json'))
by_id = {a['asset_id']: a for a in catalog['assets']}
total = 0
for kind, coll in [('venue', seed['venues']), ('vendor', seed['vendors'][:12])]:
    for i, r in enumerate(coll, 1):
        asset_id = f"{kind}-contract-{i:03d}"
        data = pdf(contract_lines(kind, r))
        path = ROOT / 'assets' / f'{asset_id}.pdf'
        path.write_bytes(data)
        total += len(data)
        a = by_id[asset_id]
        a['subjects'] = [{'app_id': 'vowplan', 'account_id': 'couple-001',
                          'object_type': kind, 'object_id': r['id']}]
        a['integrity'] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        a['presentation'] = {'alt_text': f"{kind.capitalize()} contract for {r['name']}"}
        a['provenance'] = {'dataset_id': 'vowplan-evaluation',
                           'source_ids': ['zola-anchor'] if r.get('source_url') else ['synthetic-generator']}
        a['media'] = {'document': {'page_count': 1}}
json.dump(catalog, open(ROOT / 'contribution/assets.catalog.json', 'w'), indent=2)
print('contracts total bytes', total)
