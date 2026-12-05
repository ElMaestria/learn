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
    if _lid in LESSONS:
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


# Fiches déjà rédigées en HTML (src/<id>.html = <section> ; le sommaire est
# généré ici pour appliquer étoiles, libellés et regroupements).
RAW_META = {
    '2026-11-28-pmsi': {
        'date': '2026-11-28',
        'toc': 'Le PMSI vu côté informatique',
    },
    '2026-12-01-regex': {
        'date': '2026-12-01',
        'toc': 'Les expressions régulières (regex)',
    },
    '2026-12-02-hl7v2-eai': {
        'date': '2026-12-02',
        'toc': "HL7 v2 et les moteurs d'interfaces (EAI)",
    },
    '2026-12-03-vdi': {
        'date': '2026-12-03',
        'toc': 'La VDI, ou virtualisation des postes de travail',
    },
    '2026-12-04-cybersecurite-hospitaliere': {
        'date': '2026-12-04',
        'toc': 'La cybersécurité hospitalière',
    },
    '2026-12-05-email-smtp-spf-dkim-dmarc': {
        'date': '2026-12-05',
        'toc': "L'e-mail sous le capot (SMTP, IMAP, SPF, DKIM, DMARC)",
    },
    '2026-12-05-entretien-support-windows-m365-ad': {
        'date': '2026-12-05',
        'toc': 'Windows, Microsoft 365 et Active Directory',
    },
}
RAW = list(RAW_META)

# Fiches à relire en priorité (étoile dans le sommaire et le titre).
PRIORITE = [
    '2026-12-05-entretien-support-windows-m365-ad',
    '2026-11-27-ad-ldap-sso',
    '2026-11-26-reseaux-tcpip',
    '2026-11-15-support-client-itil',
    '2026-11-13-mots-de-passe-2fa',
    '2026-11-02-dns',
    '2026-11-08-https-certificats',
    '2026-12-03-vdi',
    '2026-12-04-cybersecurite-hospitaliere',
    '2026-12-05-email-smtp-spf-dkim-dmarc',
]
PRIORITE_SET = set(PRIORITE)

# Une fiche appartient à exactement une catégorie. Le groupe « Les essentiels »
# les reprend en plus, en tête de sommaire.
CATEGORIES = [
    ('aquarium', 'Aquarium', [
        '2026-12-05-entretien-support-windows-m365-ad',
    ]),
    ('reseaux', 'Réseaux et Internet', [
        '2026-11-02-dns',
        '2026-11-08-https-certificats',
        '2026-11-26-reseaux-tcpip',
        '2026-12-05-email-smtp-spf-dkim-dmarc',
    ]),
    ('systemes', 'Systèmes, postes et infrastructure', [
        '2026-11-17-linux-ligne-de-commande',
        '2026-11-18-cloud-hebergement',
        '2026-11-21-sauvegardes',
        '2026-11-24-docker',
        '2026-12-03-vdi',
    ]),
    ('identites', 'Identités et sécurité', [
        '2026-11-13-mots-de-passe-2fa',
        '2026-11-27-ad-ldap-sso',
        '2026-12-04-cybersecurite-hospitaliere',
    ]),
    ('support', 'Support et méthodes', [
        '2026-11-10-git-github',
        '2026-11-15-support-client-itil',
    ]),
    ('sante', 'Santé numérique', [
        '2026-11-05-hds-rgpd',
        '2026-11-09-api-rest-fhir',
        '2026-11-12-interoperabilite-sante',
        '2026-11-25-ia-sante-ai-act',
        '2026-11-28-pmsi',
        '2026-12-02-hl7v2-eai',
    ]),
    ('dev', 'Développement web et données', [
        '2026-11-03-html-css-js',
        '2026-11-04-php-wordpress',
        '2026-11-06-sql',
        '2026-11-07-llm',
        '2026-11-11-python',
        '2026-11-14-seo-core-web-vitals',
        '2026-11-22-accessibilite',
        '2026-11-23-nodejs',
        '2026-12-01-regex',
    ]),
]

STAR = ('<span class="prio" title="Fiche essentielle" '
        'aria-label="Fiche essentielle">⭐</span>')

CAT_BY_ID = {}
for _cid, _clabel, _ids in CATEGORIES:
    for _id in _ids:
        if _id in CAT_BY_ID:
            errors.append(f'fiche {_id} déjà dans {CAT_BY_ID[_id][0]}')
        CAT_BY_ID[_id] = (_cid, _clabel)

def load_raw(lid, ext):
    with open(os.path.join(ROOT, 'src', lid + ext), encoding='utf-8') as f:
        return f.read().strip()

def fiche_date(lid):
    if lid in RAW_META:
        return RAW_META[lid]['date']
    return LESSONS[lid]['date']

def fiche_toc(lid):
    if lid in RAW_META:
        return RAW_META[lid]['toc']
    return LESSONS[lid]['toc']

def star_html(lid):
    return (' ' + STAR) if lid in PRIORITE_SET else ''

def toc_li(lid):
    d = fiche_date(lid)
    dt = datetime.date.fromisoformat(d)
    return (f'<li><a href="#{lid}"><time datetime="{d}">{dt.day:02d}/{dt.month:02d}</time> '
            f'<span>{esc(fiche_toc(lid))}{star_html(lid)}</span></a></li>')

def raw_links(lid):
    if lid in LESSONS:
        return LESSONS[lid].get('links', [])
    return [(c, t, u) for c, t, u, _o in LINKS.get(lid, [])]

def apply_links(lid, body):
    for ctx, lt, url in raw_links(lid):
        c = esc(ctx)
        k = body.find(c)
        if k < 0:
            errors.append(f'{lid}: lien, contexte introuvable {ctx!r}')
            continue
        new = c.replace(esc(lt), f'<a href="{html.escape(url)}">{esc(lt)}</a>', 1)
        body = body[:k] + new + body[k + len(c):]
    return body

def decorate_section(lid, section):
    """Ajoute étoile et étiquette de catégorie, sans modifier le fond de la fiche."""
    cat = CAT_BY_ID.get(lid)
    badge = ''
    if cat:
        badge = (f'<p class="fiche-meta"><span class="etiquette">{esc(cat[1])}</span></p>')
    star = star_html(lid)
    def repl_h2(m):
        return f'{m.group(1)}{m.group(2)}{star}{m.group(3)}'
    section = re.sub(
        r'(<h2 id="t-' + re.escape(lid) + r'">)(.*?)(</h2>)',
        repl_h2, section, count=1, flags=re.S)
    if badge:
        # Place the label just after the opening header, near the title.
        section = re.sub(
            r'(<header class="fiche-entete">)',
            r'\1' + badge,
            section, count=1)
    if lid in RAW_META:
        section = apply_links(lid, section)
    return section

def build_toc(ids):
    parts = []
    # Groupe des essentiels (en plus de la catégorie d'appartenance)
    ess_ids = sorted((i for i in ids if i in PRIORITE_SET),
                     key=lambda i: (fiche_date(i), i))
    parts.append('<section class="sommaire-groupe" id="sommaire-essentiels" '
                 'aria-labelledby="titre-essentiels">')
    parts.append('<h3 id="titre-essentiels">⭐ Les essentiels</h3>')
    parts.append('<ol>')
    parts.extend(toc_li(i) for i in ess_ids)
    parts.append('</ol></section>')
    for cid, clabel, cids in CATEGORIES:
        present = [i for i in sorted(cids, key=lambda x: (fiche_date(x), x)) if i in ids]
        parts.append(f'<section class="sommaire-groupe" id="sommaire-{cid}" '
                     f'aria-labelledby="titre-{cid}">')
        parts.append(f'<h3 id="titre-{cid}">{esc(clabel)}</h3>')
        parts.append('<ol>')
        parts.extend(toc_li(i) for i in present)
        parts.append('</ol></section>')
    # Liste chronologique compacte, repliée
    chrono = sorted(ids, key=lambda i: (fiche_date(i), i))
    parts.append('<details id="sommaire-chrono">')
    parts.append('<summary>Toutes les fiches par date</summary>')
    parts.append('<ol>')
    parts.extend(toc_li(i) for i in chrono)
    parts.append('</ol></details>')
    return '\n'.join(parts)

def build_catnav():
    items = [('<li><a href="#sommaire-essentiels">⭐ Les essentiels</a></li>')]
    for cid, clabel, _ in CATEGORIES:
        items.append(f'<li><a href="#sommaire-{cid}">{esc(clabel)}</a></li>')
    items.append('<li><a href="#sommaire-chrono">Toutes les fiches par date</a></li>')
    return '\n'.join(items)

def main():
    ids = sorted(list(LESSONS) + RAW)
    # Vérifier le partitionnement des catégories
    cat_ids = [i for _c, _l, group in CATEGORIES for i in group]
    if len(cat_ids) != len(set(cat_ids)):
        errors.append('identifiant en double dans CATEGORIES')
    missing = set(ids) - set(cat_ids)
    extra = set(cat_ids) - set(ids)
    if missing:
        errors.append('fiches sans catégorie : ' + ', '.join(sorted(missing)))
    if extra:
        errors.append('catégories avec id inconnu : ' + ', '.join(sorted(extra)))
    unknown_prio = [i for i in PRIORITE if i not in ids]
    if unknown_prio:
        errors.append('PRIORITE inconnu : ' + ', '.join(unknown_prio))

    sections = []
    for i in ids:
        if i in RAW_META:
            html_sec = load_raw(i, '.html')
        else:
            html_sec = build_section(i, LESSONS[i])
        sections.append(decorate_section(i, html_sec))
    sections_html = '\n\n'.join(sections)
    toc = build_toc(ids)
    catnav = build_catnav()
    with open(os.path.join(HERE, 'template.html'), encoding='utf-8') as f:
        tpl = f.read()
    out = (tpl.replace('{{CATNAV}}', catnav)
              .replace('{{TOC}}', toc)
              .replace('{{SECTIONS}}', sections_html)
              .replace('{{COUNT}}', str(len(ids))))
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(out)
    if errors:
        print('\n'.join(errors)); sys.exit(1)
    print(f'OK : {len(ids)} fiches -> index.html')

if __name__ == '__main__':
    main()
