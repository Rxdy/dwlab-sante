"""Rend docs/journal_de_bord.md en éléments reportlab (annexe des PDF). Markdown limité : titres, listes, tableaux, citations, gras, code."""
import re, os
from xml.sax.saxutils import escape
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle

def _clean(t):
    t = t.replace("→", "->").replace("≥", ">=").replace("≤", "<=").replace("≈", "~").replace("✓", "ok").replace("−", "-")
    t = t.encode("cp1252", "replace").decode("cp1252")
    t = escape(t)
    t = re.sub(r"`([^`]+)`", r'<font face="Courier" size="8">\1</font>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", t)
    return t

def journal_flowables(path, B, H2, H3, T, TH, width):
    small = ParagraphStyle("JB", parent=B, fontSize=8.5, leading=11.5, spaceAfter=3)
    quote = ParagraphStyle("JQ", parent=small, leftIndent=10, textColor=colors.HexColor("#444444"))
    out, rows = [], []
    def flush():
        if not rows: return
        n = max(len(r) for r in rows); data = [[Paragraph(_clean(c), TH if i == 0 else T) for c in r + [""]*(n-len(r))] for i, r in enumerate(rows)]
        t = Table(data, colWidths=[width/n]*n, repeatRows=1)
        t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),0.3,colors.HexColor("#b8c2cf")),("VALIGN",(0,0),(-1,-1),"TOP"),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1f3a5f")),
                               ("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),3),("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
        out.append(t); out.append(Spacer(1, 4)); rows.clear()
    for line in open(path, encoding="utf-8").read().splitlines():
        s = line.rstrip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c): continue
            rows.append(cells); continue
        flush()
        if not s.strip(): continue
        m = re.match(r"(#+)\s+(.*)", s)
        if m: out.append(Paragraph(_clean(m.group(2)), H2 if len(m.group(1)) <= 2 else H3)); continue
        if s.startswith(">"): out.append(Paragraph(_clean(s.lstrip("> ")), quote)); continue
        m = re.match(r"(\s*)[-*]\s+(.*)", s)
        if m: out.append(Paragraph(_clean(m.group(2)), small, bulletText="•")); continue
        out.append(Paragraph(_clean(s.strip()), small))
    flush()
    return out
