#!/usr/bin/env python3
"""Helper para analizar el reporte de inventario UI."""
import json
from pathlib import Path
from collections import Counter

r = json.loads(Path('reports/ui_inventory_report_latest.json').read_text(encoding='utf-8'))

print('=== IMPORT VIOLATIONS (top 20) ===')
for v in r['import_violations'][:20]:
    print(f"  {v['file']}:{v['line']} -> {v['import'][:70]}")
print(f"  ... total: {len(r['import_violations'])}")
print()

print('=== MANUAL BADGES (top 10) ===')
for b in r['manual_badges'][:10]:
    print(f"  {b['file']}:{b['line']} -> {b['content'][:70]}")
print(f"  ... total: {len(r['manual_badges'])}")
print()

print('=== LABELFRAME ISSUES (top 10) ===')
for lf in r['labelframe_audit'][:10]:
    print(f"  {lf['file']}:{lf['line']} -> {lf['content'][:70]}")
print(f"  ... total: {len(r['labelframe_audit'])}")
print()

print('=== UNIQUE HEX COLORS (top 20) ===')
hex_list = [h['hex'] for h in r['hex_colors']]
for hex_val, count in Counter(hex_list).most_common(20):
    print(f"  {hex_val}: {count} veces")
print()

print('=== FILES WITH MOST ISSUES ===')
all_issues = []
for h in r['hex_colors']:
    all_issues.append(h['file'])
for v in r['import_violations']:
    all_issues.append(v['file'])
for lf in r['labelframe_audit']:
    all_issues.append(lf['file'])
for b in r['manual_badges']:
    all_issues.append(b['file'])
file_counts = Counter(all_issues)
for f, n in file_counts.most_common(15):
    print(f"  {f}: {n} issues")
