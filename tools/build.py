#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère ../index.html à partir des textes sources (../src/*.md) et des
repères de mise en forme (spec_a.py, spec_b.py). Usage : python3 build.py"""
import html, json, re, sys, os, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from spec_a import L as LA
from spec_b import L as LB
from spec_c import L as LC
LESSONS = {**LA, **LB, **LC}
from links import LINKS
for _lid, _ls in LINKS.items():
    LESSONS[_lid].setdefault('links', []).extend((c, t, u) for c, t, u, _o in _ls)

# Petites restaurations de caractères perdus lors de l'aplatissement du texte
# (barres verticales, astérisques, soulignés) : uniquement là où c'est certain.
FIXES = {
 '2026-11-09-api-rest-fhir': [('barres verticales ,', 'barres verticales |,')],
 '2026-11-11-python': [('dossiers pycache', 'dossiers __pycache__')],
 '2026-11-13-mots-de-passe-2fa': [("sans l'envoyer**", "sans l'envoyer")],
 '2026-11-14-seo-core-web-vitals': [("*L'exploration (crawl*)", "L'exploration (crawl)"), ("robots.txt**,", "robots.txt,")],
 '2026-11-17-linux-ligne-de-commande': [('redirections (pipe) envoie', 'redirections | (pipe) envoie'),
     ('La ligne awk … sort uniq -c sort -rn head', 'La ligne awk … | sort | uniq -c | sort -rn | head'),
     ('(surtout curl … bash)', '(surtout curl … | bash)')],
 '2026-11-18-cloud-hebergement': [('grep " 404 " access.log wc -l', 'grep " 404 " access.log | wc -l')],
 '2026-11-21-sauvegardes': [('30 3 * /usr/local/bin/sauvegarde-reperes.sh', '30 3 * * * /usr/local/bin/sauvegarde-reperes.sh')],
 '2026-11-26-reseaux-tcpip': [('2>&1 grep -E', '2>&1 | grep -E'),
     ('ss -tlnp grep 3000', 'ss -tlnp | grep 3000')],
 '2026-11-22-accessibilite': [('le travail*.', 'le travail.'), (' - pour', '\n– pour')],
}
HLJS_LANG = {'html': 'xml', 'dns': 'plaintext', 'gitignore': 'plaintext', 'ssh': 'plaintext',
             'text': 'plaintext', 'http': 'plaintext'}
JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
EMOJI_SPLIT = re.compile(r'\s(?=(?:❌|⚠️|💡|👉|🆕|✅)\s)')
SENT_SPLIT = re.compile(r'(?<=[.!?…»)])\s+(?=[A-ZÉÈÀÇÔÎ«0-9📅])')
errors = []

def esc(t):
    return html.escape(t, quote=False).replace('\n', '<br>')

def date_fr(d):
    dt = datetime.date.fromisoformat(d)
    return f"{JOURS[dt.weekday()].capitalize()} {dt.day} {MOIS[dt.month-1]} {dt.year}"

def split_paragraph(t):
    out = []
    for chunk in EMOJI_SPLIT.split(t):
        chunk = chunk.strip()
        if len(chunk) <= 650:
            if chunk: out.append(chunk)
            continue
        sents, cur = SENT_SPLIT.split(chunk), ''
        for s in sents:
            if cur and len(cur) + len(s) > 450:
                out.append(cur.strip()); cur = s
            else:
                cur = (cur + ' ' + s) if cur else s
        if cur.strip(): out.append(cur.strip())
    return out

def parse(lid, spec, text):
    blocks, cur, kind = [], 0, 'p'
    def flush(upto):
        seg = text[cur:upto].strip()
        seg = re.sub(r'(^|\s)---(\s|$)', ' ', seg).strip()
        if seg: blocks.append((kind, seg))
    for m in spec['marks']:
        t = m[0]
        if t in ('h', 'h3', 'p', 'li'):
            i = text.find(m[1], cur)
            if i < 0:
                errors.append(f'{lid}: repère introuvable [{t}] {m[1]!r}'); continue
            flush(i)
            if t in ('h', 'h3'):
                blocks.append((t, m[1])); cur = i + len(m[1]); kind = 'p'
            else:
                cur = i; kind = t
        elif t in ('code', 'table'):
            i = text.find(m[1], cur)
            j = text.find(m[2], i if i >= 0 else 0)
            if i < 0 or j < 0:
                errors.append(f'{lid}: bloc introuvable [{t}] {m[1]!r} … {m[2]!r}'); continue
            flush(i)
            raw = text[i:j + len(m[2])]
            if t == 'code':
                code = m[4]
                if code == '__JSON__':
                    code = json.dumps(json.loads(raw.split(' ', 1)[1]), ensure_ascii=False, indent=2)
                blocks.append(('code', m[3], code, raw))
            else:
                blocks.append(('table', m[3], m[4], raw))
            cur = j + len(m[2]); kind = 'p'
    flush(len(text))
    return blocks

def render_blocks(blocks):
    out, in_list = [], False
    for b in blocks:
        if b[0] == 'li':
            if not in_list: out.append('<ul>'); in_list = True
            out.append(f'<li>{esc(b[1])}</li>'); continue
        if in_list: out.append('</ul>'); in_list = False
        if b[0] == 'p':
            out.extend(f'<p>{esc(p)}</p>' for p in split_paragraph(b[1]))
        elif b[0] == 'h':
            out.append(f'<h3>{esc(b[1])}</h3>')
        elif b[0] == 'h3':
            out.append(f'<h4>{esc(b[1])}</h4>')
        elif b[0] == 'code':
            lang, code = b[1], b[2]
            hl = HLJS_LANG.get(lang, lang)
            label = {'text': 'texte', 'gitignore': '.gitignore', 'ssh': 'config SSH'}.get(lang, lang)
            out.append(f'<div class="code"><span class="lang" aria-hidden="true">{esc(label)}</span>'
                       f'<pre tabindex="0" role="region" aria-label="Exemple de code ({esc(label)})">'
                       f'<code class="language-{hl}">{html.escape(code, quote=False)}</code></pre></div>')
        elif b[0] == 'table':
            head, rows = b[1], b[2]
            th = ''.join(f'<th scope="col">{esc(h)}</th>' for h in head)
            trs = []
            for r in rows:
                cells = f'<th scope="row">{esc(r[0])}</th>' + ''.join(f'<td>{esc(c)}</td>' for c in r[1:])
                trs.append(f'<tr>{cells}</tr>')
            out.append(f'<div class="table" tabindex="0" role="region" aria-label="Tableau"><table><thead><tr>{th}</tr></thead>'
                       f'<tbody>{"".join(trs)}</tbody></table></div>')
    if in_list: out.append('</ul>')
    return '\n'.join(out)

def load(name):
    with open(os.path.join(ROOT, 'src', name + '.md'), encoding='utf-8') as f:
        return f.read().strip()

def build_section(lid, spec):
    text = load(lid)
    for a, b in FIXES.get(lid, []):
        if a not in text: errors.append(f'{lid}: correction introuvable {a!r}')
        text = text.replace(a, b)
    title = spec['title']
    i = text.find(title)
    if i < 0:
        errors.append(f'{lid}: titre introuvable'); i = 0; title_len = 0
    else:
        title_len = len(title)
    text = (text[:i] + ' ' + text[i + title_len:]).strip()
    body = render_blocks(parse(lid, spec, text))
    for ctx, lt, url in spec.get('links', []):
        c = esc(ctx); k = body.find(c)
        if k < 0: errors.append(f'{lid}: lien, contexte introuvable {ctx!r}'); continue
        new = c.replace(esc(lt), f'<a href="{html.escape(url)}">{esc(lt)}</a>', 1)
        body = body[:k] + new + body[k + len(c):]
    for label, src in spec.get('addenda', []):
        body += (f'\n<aside class="precision" aria-label="{esc(label)}"><p class="precision-titre">{esc(label)}</p>'
                 f'<p>{esc(load(src))}</p></aside>')
    d = spec['date']
    return (f'<!-- FICHE {lid} -->\n<section id="{lid}" class="fiche" aria-labelledby="t-{lid}">\n'
            f'<header class="fiche-entete"><p class="date"><time datetime="{d}">{date_fr(d)}</time></p>'
            f'<h2 id="t-{lid}">{esc(title)}</h2></header>\n{body}\n'
            f'<p class="retour"><a href="#sommaire">↑ Retour au sommaire</a></p>\n</section>')

def toc_entry(lid, spec):
    dt = datetime.date.fromisoformat(spec['date'])
    return (f'<li><a href="#{lid}"><time datetime="{spec["date"]}">{dt.day:02d}/{dt.month:02d}</time> '
            f'<span>{esc(spec["toc"])}</span></a></li>')

# Fiches déjà rédigées en HTML (src/<id>.html = <section>, src/<id>.toc.html = entrée de sommaire)
RAW = ['2026-12-05-entretien-support-windows-m365-ad']

def load_raw(lid, ext):
    with open(os.path.join(ROOT, 'src', lid + ext), encoding='utf-8') as f:
        return f.read().strip()

def main():
    ids = sorted(list(LESSONS) + RAW)
    sections = '\n\n'.join(load_raw(i, '.html') if i in RAW else build_section(i, LESSONS[i]) for i in ids)
    toc = '\n'.join(load_raw(i, '.toc.html') if i in RAW else toc_entry(i, LESSONS[i]) for i in ids)
    with open(os.path.join(HERE, 'template.html'), encoding='utf-8') as f:
        tpl = f.read()
    out = tpl.replace('{{TOC}}', toc).replace('{{SECTIONS}}', sections).replace('{{COUNT}}', str(len(ids)))
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(out)
    if errors:
        print('\n'.join(errors)); sys.exit(1)
    print(f'OK : {len(ids)} fiches -> index.html')

if __name__ == '__main__':
    main()
