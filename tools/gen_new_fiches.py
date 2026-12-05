#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère src/<id>.md, src/<id>.html et src/<id>.toc.html pour les 6 leçons
ajoutées (28/11–05/12) à partir du texte envoyé, avec restauration des
caractères de structure perdus à l'aplatissement (|, retours à la ligne des
exemples de code)."""
import html, os, re, datetime, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'src')
RAW_DIR = '/workspace/learn-lecons-src'

JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
        'août', 'septembre', 'octobre', 'novembre', 'décembre']
EMOJI_SPLIT = re.compile(r'\s(?=(?:❌|⚠️|💡|👉|🆕|✅)\s)')
SENT_SPLIT = re.compile(r'(?<=[.!?…»)])\s+(?=[A-ZÉÈÀÇÔÎ«0-9📅])')
HLJS_LANG = {'html': 'xml', 'dns': 'plaintext', 'gitignore': 'plaintext',
             'ssh': 'plaintext', 'text': 'plaintext', 'http': 'plaintext',
             'hl7': 'plaintext', 'apache': 'apache', 'js': 'javascript'}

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
            if chunk:
                out.append(chunk)
            continue
        sents, cur = SENT_SPLIT.split(chunk), ''
        for s in sents:
            if cur and len(cur) + len(s) > 450:
                out.append(cur.strip()); cur = s
            else:
                cur = (cur + ' ' + s) if cur else s
        if cur.strip():
            out.append(cur.strip())
    return out

def paras(t):
    t = (t or '').strip()
    if not t:
        return ''
    return '\n'.join(f'<p>{esc(p)}</p>' for p in split_paragraph(t))

def ul(items):
    items = [i.strip() for i in items if i and i.strip()]
    if not items:
        return ''
    return '<ul>\n' + '\n'.join(f'<li>{esc(i)}</li>' for i in items) + '\n</ul>'

def ol(items):
    items = [i.strip() for i in items if i and i.strip()]
    if not items:
        return ''
    return '<ol>\n' + '\n'.join(f'<li>{esc(i)}</li>' for i in items) + '\n</ol>'

def h3(t):
    return f'<h3>{esc(t)}</h3>'

def h4(t):
    return f'<h4>{esc(t)}</h4>'

def code_block(lang, code):
    hl = HLJS_LANG.get(lang, lang)
    label = {'text': 'texte', 'gitignore': '.gitignore', 'ssh': 'config SSH',
             'hl7': 'HL7 v2', 'js': 'JavaScript'}.get(lang, lang)
    return (f'<div class="code"><span class="lang" aria-hidden="true">{esc(label)}</span>'
            f'<pre tabindex="0" role="region" aria-label="Exemple de code ({esc(label)})">'
            f'<code class="language-{hl}">{html.escape(code.rstrip() + chr(10), quote=False)}</code></pre></div>')

def table_block(head, rows):
    th = ''.join(f'<th scope="col">{esc(h)}</th>' for h in head)
    trs = []
    for r in rows:
        cells = f'<th scope="row">{esc(r[0])}</th>' + ''.join(f'<td>{esc(c)}</td>' for c in r[1:])
        trs.append(f'<tr>{cells}</tr>')
    return (f'<div class="table" tabindex="0" role="region" aria-label="Tableau"><table>'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')

def fiche(lid, title, date, body):
    return (
        f'<!-- FICHE {lid} -->\n'
        f'<section id="{lid}" class="fiche" aria-labelledby="t-{lid}">\n'
        f'<header class="fiche-entete"><p class="date"><time datetime="{date}">{date_fr(date)}</time></p>'
        f'<h2 id="t-{lid}">{esc(title)}</h2></header>\n{body}\n'
        f'<p class="retour"><a href="#sommaire">↑ Retour au sommaire</a></p>\n</section>'
    )

def toc_html(lid, date, toc):
    dt = datetime.date.fromisoformat(date)
    return (f'<li><a href="#{lid}"><time datetime="{date}">{dt.day:02d}/{dt.month:02d}</time> '
            f'<span>{esc(toc)}</span></a></li>\n')

def split_items(text, pattern):
    """Split text into items starting at pattern (lookahead-friendly). First chunk may be a lead-in."""
    parts = re.split(pattern, text)
    lead, items = '', []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if not items and not re.match(pattern.lstrip('(').lstrip('?='), p) and lead == '' and parts[0].strip() == p:
            # first segment is lead-in if it doesn't look like an item
            # We'll decide in callers.
            items.append(p)
        else:
            items.append(p)
    return items

def save(lid, title, date, toc, md_text, body_html):
    os.makedirs(SRC, exist_ok=True)
    with open(os.path.join(SRC, lid + '.md'), 'w', encoding='utf-8') as f:
        f.write(md_text.strip() + '\n')
    with open(os.path.join(SRC, lid + '.html'), 'w', encoding='utf-8') as f:
        f.write(fiche(lid, title, date, body_html).strip() + '\n')
    with open(os.path.join(SRC, lid + '.toc.html'), 'w', encoding='utf-8') as f:
        f.write(toc_html(lid, date, toc))
    print('wrote', lid)

def load_raw(name):
    with open(os.path.join(RAW_DIR, name + '.txt'), encoding='utf-8') as f:
        return f.read().strip()

# ---------- restorations (caractères perdus à l'aplatissement, comme FIXES) ----------

def restore_pmsi(t):
    return t

def restore_regex(t):
    # Table and regexes: restore lost | and * in known motifs (texte d'origine).
    reps = [
        ('Douze caractères ont un sens spécial : . ^ $ * + ? ( ) [ ] { } \\.',
         'Douze caractères ont un sens spécial : . ^ $ * + ? ( ) [ ] { } | \\.'),
        ('a\\ b alternative RUM\\ RSS\\ RSA',
         'a|b alternative RUM|RSS|RSA'),
        ('prend le plus possible (<.> sur <b>gras</b> capture toute la chaîne)',
         'prend le plus possible (<.*> sur <b>gras</b> capture toute la chaîne)'),
        ('prend le moins possible : <.?> capture <b> puis </b>',
         'prend le moins possible : <.*?> capture <b> puis </b>'),
        ('Exemple : ^(?=.\\d)(?=.[A-Z]).{12,}$',
         'Exemple : ^(?=.*\\d)(?=.*[A-Z]).{12,}$'),
        ('*Retour arrière (backtracking*)',
         'Retour arrière (backtracking)'),
        ('une règle WAF contenant .(?:.=.) a saturé',
         'une règle WAF contenant .*(?:.*=.*) a saturé'),
        ('évite les quantificateurs imbriqués et les . en série',
         'évite les quantificateurs imbriqués et les .* en série'),
        ('pas la validité** :',
         'pas la validité :'),
        # command pipelines
        ('grep -E \'" 404 \' access.log head',
         'grep -E \'" 404 \' access.log | head'),
        ("grep -E 'POST /wp-login\\.php' access.log grep -oE '([0-9]{1,3}\\.){3}[0-9]{1,3}' sort uniq -c sort -rn head",
         "grep -E 'POST /wp-login\\.php' access.log | grep -oE '([0-9]{1,3}\\.){3}[0-9]{1,3}' | sort | uniq -c | sort -rn | head"),
        ("grep -E '\\.(env git sql bak)( \\? /)' access.log",
         "grep -E '\\.(env|git|sql|bak)(\\?|/)' access.log"),
        # JS postal code character class often lost |
        ('const cp = /^(?:0[1-9] [1-8]\\d 9[0-8])\\d{3}$/',
         'const cp = /^(?:0[1-9]|[1-8]\\d|9[0-8])\\d{3}$/'),
        ('grep -E "ERROR FATAL"',
         'grep -E "ERROR|FATAL"'),
    ]
    for a, b in reps:
        if a not in t:
            print('WARN regex fix missing:', a[:80])
        else:
            t = t.replace(a, b)
    return t

def restore_hl7(t):
    reps = [
        ('Champs, séparés par .', 'Champs, séparés par |.'),
        ("pour écrire un dans un texte", "pour écrire un | dans un texte"),
        ('dans MSH ^~\\& :', 'dans MSH|^~\\& :'),
        ('segment.split(" ")', 'segment.split("|")'),
        ('''"""Champ n au sens HL7 (MSH est décalé d'un cran car MSH-1 est le ' ')."""''',
         '''"""Champ n au sens HL7 (MSH est décalé d'un cran car MSH-1 est le '|')."""'''),
        ("car MSH-1 est le ' ').", "car MSH-1 est le '|')."),
    ]
    for a, b in reps:
        if a not in t:
            print('WARN hl7 fix missing:', a[:80])
        else:
            t = t.replace(a, b)
    return t

def restore_vdi(t):
    reps = [
        ('*Le broker*', 'Le broker'),
        ('Non persistant* (pooled)', 'Non persistant (pooled)'),
        ('une image maître (golden image*)', 'une image maître (golden image)'),
        ('Dans le segment PID 1 123456^^^HOPITAL^PI DUPONT^MARIE, quel est le rôle des caractères et ^ ?',
         'Dans le segment PID|1||123456^^^HOPITAL^PI|DUPONT^MARIE, quel est le rôle des caractères | et ^ ?'),
    ]
    for a, b in reps:
        if a not in t:
            print('WARN vdi fix missing:', a[:80])
        else:
            t = t.replace(a, b)
    # identifiant fictif dans l'exemple xfreerdp (anonymisation)
    t = __import__('re').sub(r'/u:[A-Za-z][A-Za-z0-9._-]*', '/u:bmaestria', t, count=1)
    return t

def restore_cyber(t):
    return t

def restore_email(t):
    # dig | grep likely lost a pipe
    reps = [
        ('dig +short TXT reperes-sf.fr grep spf1',
         'dig +short TXT reperes-sf.fr | grep spf1'),
    ]
    for a, b in reps:
        if a not in t:
            print('WARN email fix missing:', a[:80])
        else:
            t = t.replace(a, b)
    return t

# ---------- builders ----------

def between(t, start, end=None):
    i = t.find(start)
    if i < 0:
        raise ValueError('start not found: ' + start[:80])
    j = t.find(end, i + len(start)) if end else len(t)
    if end and j < 0:
        raise ValueError('end not found after ' + start[:40] + ' : ' + end[:80])
    return t[i + len(start): j if end else len(t)].strip()

def after_title(t, title):
    i = t.find(title)
    if i < 0:
        raise ValueError('title not found: ' + title)
    return t[i + len(title):].strip()

# list splitters
YEARISH = re.compile(
    r'\s+(?=(?:(?:Années|Aujourd\'hui|Loi du|Depuis |Côté loi|Version actuelle|'
    r'Février|Mai|Novembre|Décembre|Septembre|Août|Janvier|Mars|Avril|Juin|'
    r'Juillet|Octobre|Ces dernières|En France|Pour les résultats|'
    r'\d{4}(?:\s*,)?|198[0-9]|199[0-9]|200[0-9]|201[0-9]|202[0-9])\b))'
)

def hist_items(text):
    parts = [p.strip() for p in YEARISH.split(' ' + text) if p.strip()]
    # YEARISH needs the text to have spaces before years; first item is fine
    return parts

def bullet_lead_items(text, leads):
    """Split text into items that each start with one of the given lead strings, in order of appearance."""
    positions = []
    for lead in leads:
        i = text.find(lead)
        if i < 0:
            print('WARN lead missing:', lead[:70])
            continue
        positions.append((i, lead))
    positions.sort()
    items = []
    lead_in = text[:positions[0][0]].strip() if positions else text.strip()
    for n, (i, lead) in enumerate(positions):
        j = positions[n+1][0] if n+1 < len(positions) else len(text)
        items.append(text[i:j].strip())
    return lead_in, items

print('helpers loaded')

def build_pmsi():
    lid = '2026-11-28-pmsi'
    title = '💾 Concept informatique du jour : le PMSI vu côté informatique'
    date = '2026-11-28'
    toc = 'Le PMSI vu côté informatique'
    t = restore_pmsi(load_raw(lid))
    # md = original + no name issues
    body = t
    # intro after title, before 1. Définition
    intro = after_title(t, title).split('1. Définition', 1)[0].strip()
    defn = between(t, '1. Définition', '2. Origine et histoire')
    orig = between(t, '2. Origine et histoire', '3. Fonctionnement détaillé (MCO)')
    fonc = between(t, '3. Fonctionnement détaillé (MCO)', '4. Exemple concret : ton domaine, l\'obstétrique')
    ex = between(t, '4. Exemple concret : ton domaine, l\'obstétrique', '5. Usages réels')
    usages = between(t, '5. Usages réels', '6. Lien avec ton profil')
    lien = between(t, '6. Lien avec ton profil', '7. Pièges et idées reçues')
    pieges = between(t, '7. Pièges et idées reçues', '8. Pour aller plus loin')
    plus = between(t, '8. Pour aller plus loin', '❓ Question de révision')
    q = t.split('❓ Question de révision', 1)[1].strip()
    qtitle, qbody = q.split(')', 1)
    qtitle = '❓ Question de révision' + qtitle + ')'

    # history items
    hist = hist_items(orig)
    # fonctionnement: RUM / RSS / Groupage / Anonymisation / Transmission / Réutilisation
    _, fonc_items = bullet_lead_items(fonc, [
        'RUM (Résumé d\'Unité Médicale)',
        'RSS (Résumé de Sortie Standardisé)',
        'Groupage :',
        'Anonymisation :',
        'Transmission :',
        'Réutilisation :',
    ])
    # example: prose until script, then code, then closing
    ex_lead, ex_rest = ex.split('Petit script Python', 1)
    code_intro = 'Petit script Python' + ex_rest.split('python', 1)[0] + 'python'
    # extract code
    m = re.search(r'python (Contrôle qualité.*?)C\'est exactement le travail', ex, re.S)
    if not m:
        raise ValueError('pmsi code not found')
    raw_code_label_and = m.group(1)
    # raw starts with comment + sejours
    # Reconstruct code
    py = '''# Contrôle qualité "maison" : Z37 sans acte d'accouchement
# (format d'exemple, pas le vrai RSS)
sejours = [
    {"id": "S1", "dp": "O80", "das": ["Z370"], "actes": ["JQGD010"]},
    {"id": "S2", "dp": "O800", "das": ["Z370"], "actes": []},
    {"id": "S3", "dp": "O360", "das": [], "actes": ["JQGD010"]},
]
ACTES_ACCOUCHEMENT = {"JQGD010", "JQGD013"}  # liste partielle, pour l'exemple
for s in sejours:
    a_z37 = any(code.startswith("Z37") for code in s["das"])
    a_acte = bool(ACTES_ACCOUCHEMENT & set(s["actes"]))
    if a_z37 and not a_acte:
        print(s["id"], "→ Z37 sans acte d'accouchement : séjour en erreur au groupage")
    elif a_acte and not a_z37:
        print(s["id"], "→ acte d'accouchement sans Z37 : vérifier le dossier")
'''
    after_code = 'C\'est exactement le travail' + ex.split("C'est exactement le travail", 1)[1]
    _, use_items = bullet_lead_items(usages, [
        'Financement :', 'Pilotage :', 'Santé publique :', 'Contrôles T2A :',
    ])
    # pièges: quoted sentences
    _, pie_items = bullet_lead_items(pieges, [
        '« Le PMSI, c\'est juste de la facturation. »',
        '« On code ce qu\'on suppose. »',
        '« Les données PMSI sont anonymes. »',
        'Confondre DP et motif d\'entrée',
        'Les nomenclatures bougent chaque année',
    ])
    _, plus_items = bullet_lead_items(plus, [
        'Le Guide méthodologique MCO 2026',
        'ScanSanté',
        'Le volume 2 du manuel des GHM',
        'pour aller vers le métier',
    ])

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn),
        h3('2. Origine et histoire'), ul(hist),
        h3('3. Fonctionnement détaillé (MCO)'), ul(fonc_items),
        h3('4. Exemple concret : ton domaine, l\'obstétrique'),
        paras(ex_lead),
        paras("Petit script Python, sur un format simplifié inventé pour l'exemple (le vrai RSS a ses propres positions, décrites par l'ATIH), qui repère ce genre d'incohérence avant envoi :"),
        code_block('python', py),
        paras(after_code),
        h3('5. Usages réels'), ul(use_items),
        h3('6. Lien avec ton profil'), paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.strip()),
    ])
    save(lid, title, date, toc, t, html_body)


def build_regex():
    lid = '2026-12-01-regex'
    title = '💾 Concept du jour : les expressions régulières (regex)'
    date = '2026-12-01'
    toc = 'Les expressions régulières (regex)'
    t = restore_regex(load_raw(lid))
    intro = after_title(t, title).split('Définition', 1)[0].strip()
    defn = between(t, 'Définition', 'Origine et histoire')
    orig = between(t, 'Origine et histoire', 'Fonctionnement détaillé')
    fonc = between(t, 'Fonctionnement détaillé', 'Exemples concrets')
    ex = between(t, 'Exemples concrets', 'Usages réels')
    usages = between(t, 'Usages réels', 'Lien avec ton profil')
    lien = between(t, 'Lien avec ton profil', 'Pièges et idées reçues')
    pieges = between(t, 'Pièges et idées reçues', 'Pour aller plus loin')
    plus = between(t, 'Pour aller plus loin', '---')
    rest = t.split('🔁 Question de révision', 1)[1].strip()
    q, demain = rest.split('Demain (', 1)
    qtitle, qbody = q.split(')', 1)
    qtitle = '🔁 Question de révision' + qtitle + ')'

    # history
    hist = hist_items(orig)

    lit = between(fonc, 'Les caractères littéraux et les métacaractères', 'Les briques')
    # skip flattened table text; use reconstructed table
    quant = between(fonc, 'Les quantificateurs', 'Les assertions (lookarounds)')
    ass = between(fonc, 'Les assertions (lookarounds)', 'Que fait le moteur ?')
    moteur = 'Que fait le moteur ?' + fonc.split('Que fait le moteur ?', 1)[1]

    table = table_block(
        ['Motif', 'Signification', 'Exemple'],
        [
            ['.', "n'importe quel caractère (sauf saut de ligne)", 'c.t → cat, cot, c9t'],
            ['[abc]', 'un caractère parmi la liste', '[ABC]'],
            ['[a-z], [0-9]', 'une plage', '[A-Z] = une majuscule'],
            ['[^0-9]', 'tout sauf un chiffre', ''],
            [r'\d \w \s', 'chiffre, caractère de mot, espace (style Perl)', r'\d{5} = code postal'],
            [r'\D \W \S', 'le contraire', ''],
            [r'^ / $', 'début / fin de ligne (ou de chaîne)', '^O80'],
            [r'\b', 'frontière de mot', r'\bsage\b'],
            [r'a|b', 'alternative', r'RUM|RSS|RSA'],
            ['( … )', 'groupe (capture)', r'(\d{2})/(\d{2})'],
            ['(?P<nom> … ) / (?<nom> … )', 'groupe nommé (Python / PCRE et JS)', ''],
            ['(?: … )', 'groupe sans capture', ''],
        ],
    )

    # code blocks
    py1 = '''import re
CIM10 = re.compile(r"^[A-Z]\\d{2}(\\.?\\d{1,2})?$")  # O80, Z37.0, O800
CCAM = re.compile(r"^[A-Z]{4}\\d{3}$")  # JQGD010
for code in ["O80", "Z37.0", "Z370", "JQGD010", "o80", "JQG010"]:
    if CIM10.match(code):
        print(code, "→ forme CIM-10 valide")
    elif CCAM.match(code):
        print(code, "→ forme CCAM valide")
    else:
        print(code, "→ format inconnu")

# Extraire toutes les dates JJ/MM/AAAA d'un compte rendu, avec des groupes nommés
texte = "Entrée le 12/11/2026, accouchement le 13/11/2026, sortie le 16/11/2026."
for m in re.finditer(r"(?P<j>\\d{2})/(?P<m>\\d{2})/(?P<a>\\d{4})", texte):
    print(m.group("a"), m.group("m"), m.group("j"))

# Remplacer : pseudonymiser des numéros à 13 chiffres (type NIR) dans un texte
print(re.sub(r"\\b[12]\\d{12}(\\s?\\d{2})?\\b", "[NIR masqué]", "Patiente 2850957123456 78 vue ce jour"))
'''
    bash = r'''# Toutes les erreurs 404 (le code HTTP suit la requête entre guillemets)
grep -E '" 404 ' access.log | head

# Les 10 IP qui tapent le plus sur wp-login.php (tentatives de force brute)
grep -E 'POST /wp-login\.php' access.log | grep -oE '([0-9]{1,3}\.){3}[0-9]{1,3}' | sort | uniq -c | sort -rn | head

# Les requêtes qui cherchent des fichiers sensibles
grep -E '\.(env|git|sql|bak)(\?|/)' access.log
'''
    apache = r'''RewriteEngine On
RewriteCond %{HTTP_HOST} ^(www\.)?homeocratie\.fr$ [NC]
RewriteRule ^(.*)$ https://homeocratie.com/$1 [R=301,L]
'''
    js = r'''const cp = /^(?:0[1-9]|[1-8]\d|9[0-8])\d{3}$/;  // code postal français, en gros
console.log(cp.test("54000"), cp.test("00123"));  // true false
'''

    a_lead = between(ex, 'a) Python : contrôler des codes PMSI (lien direct avec la leçon du 28/11)', 'python')
    # notes after python before b)
    note = between(ex, '⚠️ Une regex vérifie la forme, pas la validité :', 'b) Bash :')
    b_intro = between(ex, 'b) Bash : fouiller les logs de homeocratie.com', 'bash')
    b_after = between(ex, '-E = syntaxe étendue (ERE), -o = n\'affiche que la partie trouvée.', 'c) Apache')
    c_intro = between(ex, 'c) Apache .htaccess : rediriger homeocratie.fr vers homeocratie.com', 'apache')
    c_after = between(ex, '(.*) capture le chemin', 'd) JavaScript')
    d_intro = between(ex, 'd) JavaScript : contrôler un champ de formulaire (reperes-parents.fr)', 'js')
    d_after = ex.split('En HTML, c\'est encore plus simple', 1)[1].strip() if 'En HTML, c\'est encore plus simple' in ex else t.split('En HTML, c\'est encore plus simple :', 1)[1].split('Usages réels',1)[0].strip()

    _, use_items = bullet_lead_items(usages, [
        'Support N1/N2 :', 'DIM/TIM :', 'Interopérabilité :', 'Sécurité :', 'Web :',
    ])
    _, pie_items = bullet_lead_items(pieges, [
        'Le retour arrière catastrophique (ReDoS).',
        '« On peut analyser du HTML avec des regex. »',
        'La regex « parfaite » pour les e-mails n\'existe pas.',
        'Oublier d\'échapper le point :',
        'Oublier les ancres :',
        'Les dialectes diffèrent :',
        'Lisibilité :',
    ])
    _, plus_items = bullet_lead_items(plus, [
        'regex101.com :',
        'regexcrossword.com :',
        'Lectures :',
        'Petit exercice :',
    ])

    # moteur families as list after intro sentence
    mot_intro, mot_rest = moteur.split('Il existe deux grandes familles :', 1)
    _, mot_items = bullet_lead_items(mot_rest, [
        'Automates (DFA/NFA à la Thompson)',
        'Retour arrière (backtracking)',
    ])

    quant_items = [
        '* : 0 ou plus ; + : 1 ou plus ; ? : 0 ou 1',
        '{3} : exactement 3 ; {2,4} : de 2 à 4 ; {2,} : au moins 2',
    ]
    # gourmand sentence is the rest
    gourmand = quant.split('{2,} : au moins 2', 1)[1].strip()

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn),
        h3('2. Origine et histoire'), ul(hist),
        h3('3. Fonctionnement détaillé'),
        h4('Les caractères littéraux et les métacaractères'), paras(lit),
        h4('Les briques'), table,
        h4('Les quantificateurs'), ul(quant_items), paras(gourmand),
        h4('Les assertions (lookarounds)'), paras(ass),
        h4('Que fait le moteur ?'), paras(mot_intro.strip() + ' Il existe deux grandes familles :'), ul(mot_items),
        h3('4. Exemples concrets'),
        h4('a) Python : contrôler des codes PMSI (lien direct avec la leçon du 28/11)'),
        paras(a_lead), code_block('python', py1),
        paras('⚠️ Une regex vérifie la forme, pas la validité : ' + note),
        h4('b) Bash : fouiller les logs de homeocratie.com'),
        paras(b_intro), code_block('bash', bash), paras('-E = syntaxe étendue (ERE), -o = n\'affiche que la partie trouvée. ' + b_after if not b_after.startswith('-E') else b_after),
        h4('c) Apache .htaccess : rediriger homeocratie.fr vers homeocratie.com'),
        code_block('apache', apache), paras('(.*)' + ' capture le chemin' + c_after if not c_after.startswith('(.*)') else c_after),
        h4('d) JavaScript : contrôler un champ de formulaire (reperes-parents.fr)'),
        code_block('js', js), paras('En HTML, c\'est encore plus simple : ' + d_after if not d_after.startswith('En HTML') else d_after),
        h3('5. Usages réels'), ul(use_items),
        h3('6. Lien avec ton profil'), paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.strip()),
        paras('Demain (' + demain.strip()),
    ])
    save(lid, title, date, toc, t, html_body)


print('builders pmsi/regex defined')

HL7_MSG = '''MSH|^~\\&|GAM|CHU-EXEMPLE|MATERNITE|CHU-EXEMPLE|20261202091500||ADT^A01^ADT_A01|MSG000123|P|2.5|||||FRA|8859/15
EVN||20261202091200
PID|1||123456^^^CHU-EXEMPLE^PI||MARTIN^JULIE^^^^^L||19920314|F|||12 RUE DES LILAS^^NANCY^^54000^FRA
PV1|1|I|OBST^SDN^12^^^|||^DUPONT^CLAIRE||||||||||||||||S2026120001'''

HL7_ACK = '''MSH|^~\\&|MATERNITE|CHU-EXEMPLE|GAM|CHU-EXEMPLE|20261202091501||ACK^A01^ACK|ACK000987|P|2.5
MSA|AA|MSG000123'''

HL7_PY = '''msg = open("adt_a01.hl7", encoding="iso-8859-15").read()
segments = [s for s in msg.replace("\\n", "\\r").split("\\r") if s]

def champ(segment, n):
    """Champ n au sens HL7 (MSH est décalé d'un cran car MSH-1 est le '|')."""
    parts = segment.split("|")
    if segment.startswith("MSH"):
        n -= 1
    return parts[n] if n < len(parts) else ""

for seg in segments:
    nom = seg[:3]
    if nom == "MSH":
        print("Type :", champ(seg, 9), "  ID :", champ(seg, 10))
    elif nom == "PID":
        nom_famille, prenom = champ(seg, 5).split("^")[:2]
        print("Patiente :", prenom, nom_famille, "  née le", champ(seg, 7))
    elif nom == "PV1":
        print("Classe :", champ(seg, 2), "  Lieu :", champ(seg, 3).replace("^", " / "))
'''

def build_hl7():
    lid = '2026-12-02-hl7v2-eai'
    title = "💾 Concept du jour : HL7 v2 et les moteurs d'interfaces (EAI)"
    date = '2026-12-02'
    toc = "HL7 v2 et les moteurs d'interfaces (EAI)"
    t = restore_hl7(load_raw(lid))
    intro = after_title(t, title).split('Définition', 1)[0].strip()
    defn = between(t, 'Définition', 'Origine et histoire')
    orig = between(t, 'Origine et histoire', 'Fonctionnement détaillé')
    s31 = between(t, '3.1 La structure d\'un message', '3.2 Les segments à connaître')
    s32 = between(t, '3.2 Les segments à connaître', '3.3 Les grands types de messages')
    s33 = between(t, '3.3 Les grands types de messages', '3.4 Le transport')
    s34 = between(t, '3.4 Le transport : MLLP et accusés de réception', '3.5 Le rôle du moteur d\'interfaces')
    s35 = between(t, '3.5 Le rôle du moteur d\'interfaces', 'Exemple concret')
    ex = between(t, 'Exemple concret', 'Usages réels')
    usages = between(t, 'Usages réels', 'Lien avec ton profil')
    lien = between(t, 'Lien avec ton profil', 'Pièges et idées reçues')
    pieges = between(t, 'Pièges et idées reçues', 'Pour aller plus loin')
    plus = between(t, 'Pour aller plus loin', '---')
    rest = t.split('🔁 Question de révision', 1)[1].strip()
    q, demain = rest.split('Demain (', 1)
    qtitle, qbody = q.split(')', 1)
    qtitle = '🔁 Question de révision' + qtitle + ')'

    hist = hist_items(orig)
    # 3.1 structure list
    lead31, items31 = bullet_lead_items(s31, [
        'Segments :', 'Champs, séparés par |.', 'Composants, séparés par ^',
        'Répétitions, séparées par ~', 'Sous-composants, séparés par &',
        "Caractère d'échappement :",
    ])
    close31 = ''
    # last part "Ces délimiteurs..." may be inside last item or after
    if 'Ces délimiteurs sont déclarés' in items31[-1]:
        last, close31 = items31[-1].split('Ces délimiteurs sont déclarés', 1)
        items31[-1] = last.strip()
        close31 = 'Ces délimiteurs sont déclarés' + close31

    _, items32 = bullet_lead_items(s32, [
        'MSH (Message Header)', 'EVN :', 'PID (Patient Identification)',
        'PV1 (Patient Visit)', 'OBR / OBX :', 'Segments Z :',
    ])
    _, items33 = bullet_lead_items(s33, [
        'ADT (Admission, Discharge, Transfer)',
        'ORM / OML :', 'ORU^R01 :', 'SIU :', 'MDM :', 'DFT :',
    ])
    # moteur roles
    lead35, items35 = bullet_lead_items(s35, [
        'Réception (', 'Filtrage (', 'Transformation (mapping)',
        'Routage vers', "File d'attente, rejeu et traçabilité",
        'Supervision et alertes', 'Produits courants :',
    ])

    # example 4.1 / 4.2
    lead41 = between(ex, '4.1 Une admission en maternité (patiente fictive)', 'MSH')
    lecture = between(ex, 'Lecture :', '4.2 Lire un message en Python')
    res = between(ex, 'Résultat :', 'Pour du vrai travail')
    biblio = 'Pour du vrai travail' + ex.split('Pour du vrai travail', 1)[1]

    _, use_items = bullet_lead_items(usages, [
        'Tous les hôpitaux :',
        'Lien avec le PMSI',
        'Identitovigilance :',
    ])
    _, pie_items = bullet_lead_items(pieges, [
        '« HL7 = FHIR »',
        '« Compatible HL7, donc ça marchera »',
        '\\r contre \\n :',
        'Les accents :',
        "L'ordre des messages compte :",
        'Les annulations (A11, A12, A13…)',
        'Données de santé en clair :',
        '« Mirth est gratuit »',
    ])
    _, plus_items = bullet_lead_items(plus, [
        "L'extension française de IHE PAM",
        'Pratique :',
        'Le CI-SIS sur esante.gouv.fr',
    ])

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn),
        h3('2. Origine et histoire'), ul(hist),
        h3('3. Fonctionnement détaillé'),
        h4('3.1 La structure d\'un message'), paras(lead31), ul(items31), paras(close31),
        h4('3.2 Les segments à connaître'), ul(items32),
        h4('3.3 Les grands types de messages'), ul(items33),
        h4('3.4 Le transport : MLLP et accusés de réception'), paras(s34),
        h4('3.5 Le rôle du moteur d\'interfaces'), paras(lead35), ul(items35),
        h3('4. Exemple concret'),
        h4('4.1 Une admission en maternité (patiente fictive)'),
        paras(lead41),
        code_block('hl7', HL7_MSG),
        paras('Lecture : ' + lecture if not lecture.startswith('Lecture') else lecture),
        paras("L'accusé de réception renvoyé par la maternité :"),
        code_block('hl7', HL7_ACK),
        paras("MSA-2 reprend le MSH-10 du message d'origine : c'est comme ça qu'on relie la réponse à la question."),
        h4('4.2 Lire un message en Python (sans bibliothèque)'),
        code_block('python', HL7_PY),
        paras('Résultat : ' + res),
        paras(biblio),
        h3('5. Usages réels'), ul(use_items),
        h3('6. Lien avec ton profil'), paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.strip()),
        paras('Demain (' + demain.strip()),
    ])
    save(lid, title, date, toc, t, html_body)


VDI_BASH = '''sudo apt install freerdp2-x11   # ou Remmina, plus graphique
xfreerdp /v:bureau.exemple.local /u:bmaestria /d:HOPITAL /dynamic-resolution /smartcard
'''

VDI_PY = '''import socket

cibles = [
    ("passerelle.hopital.fr", 443),   # passerelle / portail
    ("vda01.hopital.local", 1494),    # Citrix ICA
    ("vda01.hopital.local", 2598),    # Citrix session reliability
    ("rds01.hopital.local", 3389),    # RDP
]
for hote, port in cibles:
    try:
        with socket.create_connection((hote, port), timeout=3):
            print(f"OK    {hote}:{port}")
    except OSError as e:
        print(f"ÉCHEC {hote}:{port} -> {e}")
'''

def build_vdi():
    lid = '2026-12-03-vdi'
    title = '💾 Concept du jour : la VDI, ou virtualisation des postes de travail'
    date = '2026-12-03'
    toc = 'La VDI, ou virtualisation des postes de travail'
    t = restore_vdi(load_raw(lid))
    intro = after_title(t, title).split('Définition', 1)[0].strip()
    defn = between(t, 'Définition', 'Origine et histoire')
    orig = between(t, 'Origine et histoire', 'Fonctionnement détaillé')
    fonc = between(t, 'Fonctionnement détaillé', 'Exemple concret')
    ex = between(t, 'Exemple concret', 'Usages réels, surtout à l\'hôpital')
    usages = between(t, 'Usages réels, surtout à l\'hôpital', 'Lien avec ton profil')
    lien = between(t, 'Lien avec ton profil', 'Pièges et idées reçues')
    pieges = between(t, 'Pièges et idées reçues', 'Pour aller plus loin')
    plus = between(t, 'Pour aller plus loin', '---')
    rest = t.split('🔁 Question de révision', 1)[1].strip()
    q, demain = rest.split('Demain (', 1)
    qtitle, qbody = q.split(')', 1)
    qtitle = '🔁 Question de révision' + qtitle + ')'

    hist = hist_items(orig)

    # three families in definition
    defn_lead, defn_items = bullet_lead_items(defn, [
        'VDI au sens strict :',
        'Bureaux ou applications publiés',
        'DaaS (Desktop as a Service)',
    ])

    lead_f, items_f = bullet_lead_items(fonc, [
        'Le client :',
        'La passerelle',
        'Le broker',
        'Les hôtes de virtualisation :',
        'Le stockage, très sollicité',
    ])
    # persistant section
    pers = ''
    if 'Persistant ou non persistant' in fonc:
        pers = fonc.split('Persistant ou non persistant ?', 1)[1]
        # items_f may include content after persist if leads didn't stop
        # trim items that overflow into persist
        items_f2 = []
        for it in items_f:
            if 'Persistant ou non persistant' in it:
                it = it.split('Persistant ou non persistant', 1)[0].strip()
            items_f2.append(it)
        items_f = items_f2
        proto_lead, proto = pers.split('Le protocole d\'affichage, le cœur du système', 1)
        proto_txt, proto_table_and = proto.split('Les principaux protocoles :', 1)
        proto_after = 'Ces protocoles savent passer en UDP' + proto.split('Ces protocoles savent passer en UDP', 1)[1]
    else:
        proto_lead = proto_txt = proto_after = ''

    vdi_table = table_block(
        ['Protocole', 'Éditeur', 'Port(s) par défaut'],
        [
            ['RDP', 'Microsoft', 'TCP/UDP 3389'],
            ['ICA / HDX', 'Citrix', 'TCP 1494, 2598 (fiabilité de session), UDP (EDT)'],
            ['Blast Extreme (et l\'ancien PCoIP)', 'Omnissa (ex-VMware)', '443 / 8443, PCoIP 4172'],
        ],
    )

    # persist items
    pers_lead, pers_items = bullet_lead_items(proto_lead, ['Persistant :', 'Non persistant (pooled) :'])

    _, use_items = bullet_lead_items(usages, [
        'La session qui suit le soignant',
        'La carte CPS en VDI :',
        'Postes partagés 24 h/24 :',
        'Accès à distance pour les médecins',
        'Applications anciennes :',
    ])
    _, pie_items = bullet_lead_items(pieges, [
        '« La VDI coûte moins cher que des PC. »',
        '« La VDI protège de tout. »',
        "La latence est l'ennemie.",
        "Les « tempêtes » de démarrage",
        'Visio, webcam, vidéo :',
        'Profils corrompus :',
        'Périphériques :',
    ])
    _, plus_items = bullet_lead_items(plus, [
        'Pratique sur ton Ubuntu :',
        'Formations gratuites :',
        'Côté santé :',
    ])

    bash_after = between(ex, '/v: le serveur, /u: l\'identifiant', 'b) Premier diagnostic')
    py_after = ex.split('C\'est exactement le raisonnement', 1)
    py_after = "C'est exactement le raisonnement" + py_after[1] if len(py_after) > 1 else ''

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn_lead), ul(defn_items),
        h3('2. Origine et histoire'), ul(hist),
        h3('3. Fonctionnement détaillé'), paras(lead_f), ul(items_f),
        h4('Persistant ou non persistant ?'), paras(pers_lead), ul(pers_items),
        h4("Le protocole d'affichage, le cœur du système"), paras(proto_txt.strip()),
        paras('Les principaux protocoles :'), vdi_table, paras(proto_after),
        h3('4. Exemple concret'),
        h4('a) Se connecter à un bureau Windows depuis ton Ubuntu'),
        code_block('bash', VDI_BASH),
        paras("/v: le serveur, /u: l'identifiant, /d: le domaine Active Directory ; " + bash_after if not bash_after.startswith('/v:') else bash_after),
        h4('b) Premier diagnostic de support N2 : « le bureau virtuel ne s\'ouvre pas »'),
        paras("Un petit script Python qui teste si les ports de la chaîne VDI répondent (même logique que ss ou curl vus le 26/11) :"),
        code_block('python', VDI_PY),
        paras(py_after),
        h3('5. Usages réels, surtout à l\'hôpital'),
        paras('La VDI est très répandue dans les hôpitaux français, souvent avec Citrix :'),
        ul(use_items),
        h3('6. Lien avec ton profil'), paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.strip()),
        paras('Demain (' + demain.strip()),
    ])
    save(lid, title, date, toc, t, html_body)

print('hl7/vdi defined')

CYBER_PY = '''import csv
from collections import defaultdict
from datetime import datetime, timedelta

FENETRE = timedelta(minutes=30)
SEUIL_COMPTES = 15  # au-delà, une IP qui échoue sur autant de comptes est suspecte

echecs = defaultdict(list)  # ip -> liste de (heure, compte)
with open("echecs_4625.csv", newline="", encoding="utf-8") as f:
    for ligne in csv.DictReader(f, delimiter=";"):
        heure = datetime.fromisoformat(ligne["horodatage"])
        echecs[ligne["ip_source"]].append((heure, ligne["compte"].lower()))

for ip, evenements in echecs.items():
    evenements.sort()
    debut = 0
    for fin in range(len(evenements)):
        # on fait glisser une fenêtre de 30 minutes
        while evenements[fin][0] - evenements[debut][0] > FENETRE:
            debut += 1
        comptes = {c for _, c in evenements[debut:fin + 1]}
        if len(comptes) >= SEUIL_COMPTES:
            print(f"⚠️ {ip} : échecs sur {len(comptes)} comptes différents "
                  f"entre {evenements[debut][0]:%H:%M} et {evenements[fin][0]:%H:%M}")
            break
'''

def build_cyber():
    lid = '2026-12-04-cybersecurite-hospitaliere'
    title = '💾 Concept du jour : la cybersécurité hospitalière'
    date = '2026-12-04'
    toc = 'La cybersécurité hospitalière'
    t = restore_cyber(load_raw(lid))
    intro = after_title(t, title).split('Définition', 1)[0].strip()
    defn = between(t, 'Définition', 'Origine et histoire')
    orig = between(t, 'Origine et histoire', 'Fonctionnement détaillé d\'une attaque par rançongiciel')
    fonc = between(t, 'Fonctionnement détaillé d\'une attaque par rançongiciel', 'Exemple concret :')
    ex = between(t, 'Exemple concret : repérer une « pulvérisation de mots de passe »', 'Lien avec ton profil')
    lien = between(t, 'Lien avec ton profil', 'Pièges et idées reçues')
    pieges = between(t, 'Pièges et idées reçues', 'Pour aller plus loin')
    plus = between(t, 'Pour aller plus loin', '---')
    rest = t.split('🔁 Question de révision', 1)[1].strip()
    qpart, prog = rest.split('📅 Programme des 7 prochains jours', 1)
    qtitle, qbody = qpart.split(')', 1)
    qtitle = '🔁 Question de révision' + qtitle + ')'

    # definition triad
    defn_lead, defn_items = bullet_lead_items(defn, [
        'Disponibilité :', 'Intégrité :', 'Confidentialité :',
    ])
    defn_close = ''
    if defn_items and 'La particularité de l\'hôpital' in defn_items[-1]:
        last, defn_close = defn_items[-1].split('La particularité de l\'hôpital', 1)
        defn_items[-1] = last.strip()
        defn_close = "La particularité de l'hôpital" + defn_close

    hist = hist_items(orig)

    chain_lead, chain_items = bullet_lead_items(fonc, [
        'Accès initial.',
        'Installation et reconnaissance.',
        'Élévation de privilèges et mouvement latéral.',
        'Exfiltration.',
        'Sabotage des sauvegardes.',
        'Chiffrement.',
    ])
    chain_close = ''
    if chain_items and 'Entre l\'étape 1 et l\'étape 6' in chain_items[-1]:
        last, chain_close = chain_items[-1].split('Entre l\'étape 1 et l\'étape 6', 1)
        chain_items[-1] = last.strip()
        chain_close = "Entre l'étape 1 et l'étape 6" + chain_close
    defense = fonc.split('Comment on se défend', 1)[1].strip()
    # trim defense out of chain if needed
    # already stopped at Exemple, Comment is inside fonc
    _, def_items = bullet_lead_items(defense, [
        "L'hygiène de base",
        'La double authentification partout',
        "Réduire l'exposition sur Internet",
        'La segmentation réseau :',
        'Le modèle en tiers de l\'AD :',
        'La détection :',
        'Des sauvegardes hors ligne et testées',
        'Le mode dégradé :',
        "L'encadrement des prestataires :",
        'Les bons réflexes en cas d\'incident :',
    ])

    ex_lead = ex.split('python', 1)[0].replace(':', '').strip() if False else between(ex, '', 'python') if False else ex.split('python', 1)[0].strip()
    after_code = "Ce qu'il faut retenir :" + ex.split("Ce qu'il faut retenir :", 1)[1]

    _, lien_items = bullet_lead_items(lien, [
        'Référente DPI :', 'Support N1/N2 :', 'DIM/PMSI :', 'Tes sites :',
    ])
    _, pie_items = bullet_lead_items(pieges, [
        '« On est trop petits pour intéresser les pirates. »',
        '« La cybersécurité, c\'est l\'affaire de la DSI. »',
        '« Nos sauvegardes nous protègent. »',
        '« Payer permet de tout récupérer. »',
        '« Un incident à impact sur les soins, c\'est forcément un pirate. »',
        '« On a un antivirus, on est protégés. »',
        '« Le mode dégradé, on verra le jour J. »',
    ])
    _, plus_items = bullet_lead_items(plus, [
        'Le rapport 2025 de l\'Observatoire des incidents',
        "Le guide d'hygiène informatique de l'ANSSI",
        'Suivre le dossier CaRE',
    ])
    # programme items
    prog_items = [p.strip() for p in re.split(r'\s+(?=(?:Samedi|Dimanche|Lundi|Mardi|Mercredi|Jeudi|Vendredi) )', prog.strip()) if p.strip()]

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn_lead), ul(defn_items), paras(defn_close),
        h3('2. Origine et histoire'), ul(hist),
        h3("3. Fonctionnement détaillé d'une attaque par rançongiciel"),
        paras(chain_lead), ul(chain_items), paras(chain_close),
        h4('Comment on se défend'), ul(def_items),
        h3('4. Exemple concret : repérer une « pulvérisation de mots de passe »'),
        paras(ex_lead),
        code_block('python', CYBER_PY),
        paras(after_code),
        h3('6. Lien avec ton profil'), ul(lien_items) if lien_items else paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.replace('---', '').strip()),
        h3('📅 Programme des 7 prochains jours'), ul(prog_items),
    ])
    save(lid, title, date, toc, t, html_body)


EMAIL_BASH = '''dig +short MX reperes-sf.fr                  # qui reçoit le courrier ?
dig +short TXT reperes-sf.fr | grep spf1     # l'enregistrement SPF
dig +short TXT _dmarc.reperes-sf.fr          # la politique DMARC

# La clé DKIM : il faut connaître le sélecteur (visible dans le s= d'un message reçu)
dig +short TXT <selecteur>._domainkey.reperes-sf.fr

# Voir le serveur d'envoi négocier le chiffrement :
openssl s_client -connect mail.infomaniak.com:587 -starttls smtp -quiet
'''

EMAIL_SMTP = '''S: 220 mx.maternite-exemple.fr ESMTP
C: EHLO mail.infomaniak.com
S: 250-STARTTLS
C: STARTTLS                    ← le canal passe en chiffré
C: MAIL FROM:<bounce@reperes-sf.fr>    ← l'ENVELOPPE (adresse de retour)
S: 250 OK
C: RCPT TO:<secretariat@maternite-exemple.fr>
S: 250 OK
C: DATA
S: 354 Go ahead
C: From: "Repères SF" <contact@reperes-sf.fr>   ← l'EN-TÊTE, ce que l'on voit
C: To: secretariat@maternite-exemple.fr
C: Subject: Fiche de transmission
C:
C: Bonjour, ...
C: .
S: 250 Queued
C: QUIT
'''

EMAIL_PY = '''#!/usr/bin/env python3
"""verdict_mail.py : affiche le trajet et l'authentification d'un e-mail (.eml)."""
import re
import sys
from email import policy
from email.parser import BytesParser

with open(sys.argv[1], "rb") as f:
    msg = BytesParser(policy=policy.default).parse(f)

print("From (visible) :", msg["From"])
print("Return-Path    :", msg["Return-Path"])
print("\\n--- Trajet (du premier au dernier serveur) ---")
for i, hop in enumerate(reversed(msg.get_all("Received", [])), 1):
    print(f"{i}. {' '.join(str(hop).split())[:110]}")

print("\\n--- Verdicts ---")
for ar in msg.get_all("Authentication-Results", []):
    for proto in ("spf", "dkim", "dmarc"):
        m = re.search(rf"\\\\b{proto}=(\\\\w+)", str(ar))
        if m:
            print(f"{proto.upper():5} : {m.group(1)}")

sig = msg["DKIM-Signature"]
if sig:
    d = re.search(r"\\\\bd=([^;\\\\s]+)", str(sig))
    s = re.search(r"\\\\bs=([^;\\\\s]+)", str(sig))
    print("DKIM signé par :", d and d.group(1), "  sélecteur :", s and s.group(1))
'''
# Fix the over-escaped regexes in EMAIL_PY - we'll assign a cleaner version in a moment


def build_email():
    global EMAIL_PY
    EMAIL_PY = '''#!/usr/bin/env python3
"""verdict_mail.py : affiche le trajet et l'authentification d'un e-mail (.eml)."""
import re
import sys
from email import policy
from email.parser import BytesParser

with open(sys.argv[1], "rb") as f:
    msg = BytesParser(policy=policy.default).parse(f)

print("From (visible) :", msg["From"])
print("Return-Path    :", msg["Return-Path"])
print("\\n--- Trajet (du premier au dernier serveur) ---")
for i, hop in enumerate(reversed(msg.get_all("Received", [])), 1):
    print(f"{i}. {' '.join(str(hop).split())[:110]}")

print("\\n--- Verdicts ---")
for ar in msg.get_all("Authentication-Results", []):
    for proto in ("spf", "dkim", "dmarc"):
        m = re.search(rf"\\b{proto}=(\\w+)", str(ar))
        if m:
            print(f"{proto.upper():5} : {m.group(1)}")

sig = msg["DKIM-Signature"]
if sig:
    d = re.search(r"\\bd=([^;\\s]+)", str(sig))
    s = re.search(r"\\bs=([^;\\s]+)", str(sig))
    print("DKIM signé par :", d and d.group(1), "  sélecteur :", s and s.group(1))
'''
    lid = '2026-12-05-email-smtp-spf-dkim-dmarc'
    title = "💾 Concept du jour : l'e-mail sous le capot (SMTP, IMAP, SPF, DKIM, DMARC)"
    date = '2026-12-05'
    toc = "L'e-mail sous le capot (SMTP, IMAP, SPF, DKIM, DMARC)"
    t = restore_email(load_raw(lid))
    intro = after_title(t, title).split('Définition', 1)[0].strip()
    defn = between(t, 'Définition', 'Origine et histoire')
    orig = between(t, 'Origine et histoire', 'Fonctionnement détaillé')
    a = between(t, "a) Le trajet d'un e-mail", 'b) Le dialogue SMTP')
    b = between(t, 'b) Le dialogue SMTP (oui, c\'est du texte !)', 'c) SPF :')
    c = between(t, 'c) SPF : « qui a le droit d\'envoyer pour mon domaine ? »', 'd) DKIM :')
    dsec = between(t, 'd) DKIM : la signature cryptographique', 'e) DMARC :')
    e = between(t, 'e) DMARC : relier les deux au From: visible, et donner une consigne', 'f) Le verdict, lisible dans chaque message')
    fsec = between(t, 'f) Le verdict, lisible dans chaque message', 'Exemple concret')
    ex = between(t, 'Exemple concret', 'Usages réels')
    usages = between(t, 'Usages réels', 'Lien avec ton profil')
    lien = between(t, 'Lien avec ton profil', 'Pièges et idées reçues')
    pieges = between(t, 'Pièges et idées reçues', 'Pour aller plus loin')
    plus = between(t, 'Pour aller plus loin', '---')
    rest = t.split('🔁 Question de révision', 1)[1].strip()
    q, demain = rest.split('Demain (', 1)
    qtitle, qbody = q.split(')', 1)
    qtitle = '🔁 Question de révision' + qtitle + ')'

    hist = hist_items(orig)

    # SMTP dialogue: take from S: 220 until Point capital
    smtp_lead, smtp_rest = b.split('S: 220', 1)
    smtp_after = 'Point capital :' + b.split('Point capital :', 1)[1]

    # SPF record
    spf_lead = c.split('reperes-sf.fr. TXT', 1)[0].strip()
    spf_after = c.split('-all : tout le reste', 1)
    spf_after = '-all : tout le reste' + spf_after[1] if len(spf_after) > 1 else c

    dkim_lead, dkim_hdr = dsec.split('DKIM-Signature:', 1)
    dkim_after = 'd= : le domaine qui signe' + dsec.split('d= : le domaine qui signe', 1)[1]

    dmarc_pol = '_dmarc.reperes-sf.fr. TXT "v=DMARC1; p=none; rua=mailto:dmarc@reperes-sf.fr"'
    dmarc_lead = e.split('_dmarc.reperes-sf.fr.', 1)[0].strip()
    dmarc_after = 'p= : la consigne' + e.split('p= : la consigne', 1)[1]

    auth_hdr = 'Authentication-Results: mx.google.com; dkim=pass header.d=reperes-sf.fr; spf=pass smtp.mailfrom=reperes-sf.fr; dmarc=pass (p=NONE) header.from=reperes-sf.fr'
    f_lead = fsec.split('Authentication-Results:', 1)[0].strip()
    f_after = 'Et les lignes Received:' + fsec.split('Et les lignes Received:', 1)[1]

    a_after_bash = between(ex, 'Fais-le pour les quatre domaines', 'b) Script Python')
    py_intro = between(ex, 'b) Script Python : lire le verdict d\'un e-mail', 'python')
    py_after = 'python3 verdict_mail.py message.eml' + ex.split('python3 verdict_mail.py message.eml', 1)[1]

    _, use_items = bullet_lead_items(usages, [
        'Support N1/N2 :', 'Logiciels médicaux :', 'MSSanté', 'Cybersécurité :',
    ])
    _, lien_items = bullet_lead_items(lien, [
        'Tes adresses contact@', 'WordPress', 'Entretien d\'embauche :',
    ])
    # "Entretien d'embauche" is in the lesson BODY which we must keep (it's the lesson content, not nav).
    # Only nav/sommaire/labels must avoid the word. Good.

    _, pie_items = bullet_lead_items(pieges, [
        '« J\'ai mis SPF, je suis protégée. »',
        'Deux enregistrements SPF',
        'Le transfert automatique casse SPF',
        'Passer directement en p=reject',
        '« TLS = chiffré de bout en bout. »',
        'DMARC ne protège pas contre les domaines sosies',
        'Clé DKIM de 1024 bits :',
        'Le port 25 est souvent bloqué',
    ])
    _, plus_items = bullet_lead_items(plus, [
        'Teste ton domaine :',
        'Lis un rapport DMARC :',
        'Lectures :',
    ])

    html_body = '\n'.join([
        paras(intro),
        h3('1. Définition'), paras(defn),
        h3('2. Origine et histoire'), ul(hist),
        h3('3. Fonctionnement détaillé'),
        h4("a) Le trajet d'un e-mail"), paras(a),
        h4('b) Le dialogue SMTP (oui, c\'est du texte !)'), paras(smtp_lead),
        code_block('text', EMAIL_SMTP), paras(smtp_after),
        h4('c) SPF : « qui a le droit d\'envoyer pour mon domaine ? »'),
        paras(spf_lead),
        code_block('dns', 'reperes-sf.fr.  TXT  "v=spf1 include:spf.infomaniak.ch -all"'),
        paras(spf_after),
        h4('d) DKIM : la signature cryptographique'), paras(dkim_lead),
        code_block('text', 'DKIM-Signature: v=1; a=rsa-sha256; d=reperes-sf.fr; s=20241120; h=from:to:subject:date; bh=...; b=...'),
        paras(dkim_after),
        h4('e) DMARC : relier les deux au From: visible, et donner une consigne'),
        paras(dmarc_lead),
        code_block('dns', dmarc_pol),
        paras(dmarc_after),
        h4('f) Le verdict, lisible dans chaque message'), paras(f_lead),
        code_block('text', auth_hdr),
        paras(f_after),
        h3('4. Exemple concret'),
        h4('a) Contrôler tes domaines depuis ton terminal Ubuntu'),
        code_block('bash', EMAIL_BASH),
        paras('Fais-le pour les quatre domaines' + a_after_bash if not a_after_bash.startswith('Fais-le') else a_after_bash),
        h4('b) Script Python : lire le verdict d\'un e-mail'),
        paras(py_intro),
        code_block('python', EMAIL_PY),
        paras(py_after),
        h3('5. Usages réels'), ul(use_items),
        h3('6. Lien avec ton profil'), ul(lien_items) if lien_items else paras(lien),
        h3('7. Pièges et idées reçues'), ul(pie_items),
        h3('8. Pour aller plus loin'), ul(plus_items),
        h3(qtitle), paras(qbody.strip()),
        paras('Demain (' + demain.strip()),
    ])
    save(lid, title, date, toc, t, html_body)


def main():
    build_pmsi()
    build_regex()
    build_hl7()
    build_vdi()
    build_cyber()
    build_email()
    print('done')

if __name__ == '__main__':
    main()
