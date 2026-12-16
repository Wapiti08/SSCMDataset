"""Generate README workflow diagrams using only Python's standard library.

Run: python3 docs/assets/generate_workflow.py
Based on Figure 1 and Section 5.1 of https://doi.org/10.1145/3830454.3846623.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent
parts = []

def text(x, y, value, size=16, color='#b4c6dd', weight=400):
    parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(value)}</text>')

def box(x, y, w, h, title, lines, accent='#38bdf8'):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#14243a" stroke="#30465f"/>')
    parts.append(f'<rect x="{x+16}" y="{y+19}" width="4" height="22" rx="2" fill="{accent}"/>')
    text(x+30, y+36, title, 19, '#f0f6ff', 700)
    for i, line in enumerate(lines):
        text(x+20, y+65+i*23, line)

paths = []
def edge(d, delay=0, color='#38bdf8'):
    parts.append(f'<path d="{d}" fill="none" stroke="#46627e" stroke-width="2" marker-end="url(#arrow)"/>')
    paths.append((d, delay, color))

parts.append('''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="790" viewBox="0 0 1200 790" role="img" aria-labelledby="title desc">
<title id="title">SSCMDataset: simulation workflow and analysis pipeline</title>
<desc id="desc">Scenarios and normal activity feed a controlled testbed. Azure Log Analytics and direct local collection converge into transformation, pseudonymization, parsing, stage labeling, chain reconstruction, and analysis. C2 provenance is used for ground truth, not defender metrics.</desc>
<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#46627e"/></marker></defs>
<style>text{font-family:Arial,Helvetica,sans-serif}.pulse{stroke-dasharray:3 27;stroke-linecap:round;animation:flow 2.4s linear infinite}@keyframes flow{to{stroke-dashoffset:-120}}@media(prefers-reduced-motion:reduce){.pulse{animation:none;display:none}}</style>
<rect width="1200" height="790" rx="24" fill="#0a1425"/>
''')
text(38, 49, 'SSCMDataset / SynthChain', 29, '#f0f6ff', 700)
text(38, 78, 'FROM CONTROLLED EXECUTION TO CROSS-SOURCE EVIDENCE', 13, '#64d9e9', 700)
text(38, 121, '01  EMULATE', 13, '#38bdf8', 700)
text(435, 121, '02  COLLECT', 13, '#38bdf8', 700)
text(834, 121, '03  PREPARE', 13, '#a78bfa', 700)
box(38, 143, 330, 110, 'Scenarios + everyday activity', ['7 supply chain scenarios', 'Browsing / office / development'])
box(38, 285, 330, 145, 'Controlled testbed', ['Windows / Linux / Docker', 'Development and office hosts', 'Instrumented workloads'])
box(435, 143, 330, 110, 'Azure Log Analytics', ['Supported agent-based sources', 'Windows events / Syslog'])
box(435, 320, 330, 110, 'Direct local collection', ['Host and network telemetry', 'e.g. Zeek / Suricata'])
box(834, 143, 328, 287, 'Common processing', ['Transform fields', 'Pseudonymize identifiers', 'Parse heterogeneous records', '', 'Output: unified schema'], '#a78bfa')
edge('M 203 253 V 285')
edge('M 368 335 H 400 V 198 H 435', .2)
edge('M 368 380 H 435', .4)
edge('M 765 198 H 834', .6)
edge('M 765 375 H 834', .8)
text(38, 490, '04  OFFLINE ANALYSIS', 13, '#2dd4bf', 700)
box(834, 514, 328, 115, 'Tag / label stages', ['Rule-based event matching', 'Defender-visible evidence'], '#2dd4bf')
box(435, 514, 330, 115, 'Reconstruct chains', ['Connect events across sources', 'Align with reference TTPs'], '#2dd4bf')
box(38, 514, 330, 115, 'Compare & analyze', ['Coverage / gaps / ambiguity', 'Single-source vs. fused evidence'], '#2dd4bf')
edge('M 998 430 V 514', 1, '#a78bfa')
edge('M 834 572 H 765', 1.2, '#2dd4bf')
edge('M 435 572 H 368', 1.4, '#2dd4bf')
parts.append('<rect x="38" y="664" width="1124" height="61" rx="12" fill="#172536"/>')
text(58, 690, 'GROUND TRUTH', 12, '#fbbf24', 700)
text(217, 690, 'C2 / operator records + verified payload annotations', 16, '#dce8f6')
text(217, 712, 'Attacker-side provenance is excluded from defender observability metrics.', 14)
text(38, 758, 'Adapted from paper Figure 1 + Section 5.1  |  Simplified overview; motion indicates data flow only.', 13)
base = ''.join(parts)
(OUT / 'workflow-static.svg').write_text(base + '</svg>')
animated = ''.join(f'<path class="pulse" d="{d}" fill="none" stroke="{color}" stroke-width="4" style="animation-delay:-{delay}s"/>' for d, delay, color in paths)
(OUT / 'workflow.svg').write_text(base + animated + '</svg>')
print('Generated animated and static SVG diagrams.')
