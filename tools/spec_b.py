# -*- coding: utf-8 -*-
# Spécification de mise en forme des fiches (partie B : 11/11 -> 22/11).
L = {}

L['2026-11-11-python'] = dict(
 date='2026-11-11', toc='Python et tes premiers scripts utiles',
 title="🐍 Leçon du jour : Python et tes premiers scripts utiles",
 marks=[
  ('h','1. Définition'),('p','Généraliste, parce'),('p','Il est surtout réputé'),
  ('h','2. Origine et histoire'),('li','Décembre 1989 :'),('li','1991 :'),('li','2000 : Python 2.0.'),('li','2008 :'),('li','2018 :'),('li','Aujourd’hui :'),
  ('h','3. Comment ça fonctionne vraiment'),('p','L’indentation fait partie'),('p','Typage dynamique'),('p','Une bibliothèque standard'),('p','Les environnements virtuels'),
  ('code','bash python3 --version','# installer un paquet dedans','bash',r'''python3 --version # vérifier la version installée
python3 -m venv .venv # créer un environnement pour le projet
source .venv/bin/activate # l'activer (Windows : .venv\Scripts\activate)
pip install requests # installer un paquet dedans'''),
  ('h','4. Script utile n°1 : surveiller tes trois sites'),
  ('code','python surveille_sites.py import socket','certificat illisible : {erreur}")','python',r'''# surveille_sites.py
import socket
import ssl
import time
import urllib.request

SITES = ["homeocratie.com", "disette.fr", "reperes-sf.fr"]

def statut_http(domaine):
    """Renvoie le code HTTP de la page d'accueil (200 = tout va bien)."""
    requete = urllib.request.Request(
        f"https://{domaine}", headers={"User-Agent": "Mozilla/5.0 (verif-perso)"}
    )
    try:
        with urllib.request.urlopen(requete, timeout=10) as reponse:
            return reponse.status
    except Exception as erreur:
        return f"ERREUR : {erreur}"

def jours_avant_expiration(domaine):
    """Se connecte en TLS et lit la date de fin du certificat."""
    contexte = ssl.create_default_context()
    with socket.create_connection((domaine, 443), timeout=10) as sock:
        with contexte.wrap_socket(sock, server_hostname=domaine) as tls:
            certificat = tls.getpeercert()
    expiration = ssl.cert_time_to_seconds(certificat["notAfter"])
    return int((expiration - time.time()) // 86400)

for site in SITES:
    code = statut_http(site)
    try:
        jours = jours_avant_expiration(site)
        alerte = " ⚠️ à renouveler bientôt !" if jours < 15 else ""
        print(f"{site:20} HTTP {code} certificat : {jours} jours{alerte}")
    except Exception as erreur:
        print(f"{site:20} HTTP {code} certificat illisible : {erreur}")'''),
  ('p','Lance-le avec'),('li','import, pour'),('li','def, pour'),('li','les chaînes formatées'),('li','try/except'),('li','with, pour'),('li','la boucle for'),('p','Étape suivante possible'),
  ('h','5. Script utile n°2 : préparer tes images pour WordPress'),
  ('code','python nettoie_images.py import re','fichier.rename(nouveau)','python',r'''# nettoie_images.py
import re
import unicodedata
from pathlib import Path

DOSSIER = Path("images_a_publier")

def slug(texte):
    texte = unicodedata.normalize("NFKD", texte) # « é » devient « e » + accent séparé
    texte = texte.encode("ascii", "ignore").decode() # on jette l'accent
    texte = re.sub(r"[^a-zA-Z0-9]+", "-", texte).strip("-") # tout le reste devient « - »
    return texte.lower()

for fichier in DOSSIER.iterdir():
    if fichier.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        nouveau = fichier.with_name(slug(fichier.stem) + fichier.suffix.lower())
        if nouveau != fichier and not nouveau.exists():
            print(f"{fichier.name} → {nouveau.name}")
            fichier.rename(nouveau)'''),
  ('p','Par prudence'),
  ('h','6. Usages réels et lien avec ton profil'),('p','Service client et support'),('p','Tes sites : surveillance'),('p','Ta recherche d’emploi'),
  ('h','7. Pièges et idées reçues'),
  ('h','8. Pour aller plus loin'),('li','Lire le tutoriel'),('li','Lire Automate'),('li','Relever un mini-défi'),
  ('h','❓ Question de révision (Git et GitHub, leçon d’hier)'),('p','Demain, on parle de l’interopérabilité'),
 ])

L['2026-11-12-interoperabilite-sante'] = dict(
 date='2026-11-12', toc='Interopérabilité en santé : INS, Mon espace santé, DMP, MSSanté, Pro Santé Connect',
 title="Leçon du jeudi 12 novembre : l’interopérabilité en santé en France, avec l’INS, Mon espace santé, le DMP, MSSanté et Pro Santé Connect.",
 marks=[
  ('h','1. Définition'),('p','On la décrit souvent'),('li','la couche technique'),('li','la couche syntaxique'),('li','la couche sémantique'),('p','En France, une condition'),
  ('h','2. Un peu d’histoire'),('li','2004 :'),('li','2016 :'),('li','1er janvier 2021'),('li','1er janvier 2023'),('li','Janvier 2022'),('li','Ségur du numérique'),
  ('h','3. Les briques une par une'),('h3','🆔 L’INS (Identité Nationale de Santé)'),('p','Le logiciel interroge'),('p','Une identité a l’un'),('p','Règle à retenir'),
  ('h3','📁 Le DMP et Mon espace santé'),('p','Quelques chiffres'),('p','Pour toi en particulier'),
  ('h3','✉️ MSSanté (Messageries Sécurisées de Santé)'),('p','Les patients ont aussi'),
  ('h3','🔐 Pro Santé Connect (PSC) et e-CPS'),('p','On s’y authentifie'),
  ('h3','🔗 Ce qui relie tout ça'),
  ('h','4. Un exemple concret, en Python, pour rester dans le thème d’hier'),
  ('code','python def cle_nir','# affiche la clé attendue','python',r'''def cle_nir(nir13: str) -> int:
    """Calcule la clé de contrôle à partir des 13 premiers caractères du NIR."""
    s = nir13.upper().replace("2A", "19").replace("2B", "18")
    return 97 - (int(s) % 97)

def nir_valide(nir15: str) -> bool:
    nir15 = nir15.replace(" ", "")
    return len(nir15) == 15 and cle_nir(nir15[:13]) == int(nir15[13:])

# Exemple fictif (ne jamais tester avec un vrai NIR de patiente !)
base = "2850775123456"
print(base, cle_nir(base)) # affiche la clé attendue'''),
  ('p','⚠️ Une clé correcte'),('p','Côté PSC'),('li','ton logiciel te renvoie'),('li','tu valides sur ton e-CPS'),('li','PSC renvoie au logiciel'),('p','Le logiciel ne reçoit jamais'),
  ('h','5. Le parcours d’une patiente, de bout en bout'),('li','Tu t’es connectée'),('li','Le logiciel récupère'),('li','Tu verses le compte rendu'),('li','Tu envoies un courrier'),('li','Le jour de l’accouchement'),
  ('h','6. Le lien avec ton profil'),('li','référente identitovigilance'),('li','chargée de déploiement'),('li','support utilisateurs chez'),('li','ambassadrice Mon espace santé'),('p','Pour reperes-sf.fr, une fiche'),
  ('h','7. Pièges et idées reçues'),
  ('h','8. Pour aller plus loin'),('li','Le site de l’ANS'),('li','Active ton e-CPS'),('li','Lis le RNIV'),
  ('h','❓ Question de révision (Python, hier)'),('p','Demain, on parle mots de passe'),
 ],
 addenda=[('Précision envoyée le 13/11', 'x-1113-note')])

L['2026-11-13-mots-de-passe-2fa'] = dict(
 date='2026-11-13', toc='Mots de passe, hachage et double authentification',
 title="🔐 Vendredi 13 novembre : mots de passe, hachage et double authentification",
 marks=[
  ('h','Définitions'),('li','ce que je sais :'),('li','ce que je possède :'),('li','ce que je suis :'),
  ("p","On parle d'authentification multifacteur"),('p','Hacher (hashing)'),('li','déterministe :'),('li','à sens unique :'),('li','sensible :'),
  ('p','⚠️ Il ne faut pas confondre'),("li","l'encodage (Base64)"),('li','le chiffrement (AES'),("li","le hachage n'est"),('p','Un site sérieux'),
  ("h","Un peu d'histoire"),('li','Années 1970, Unix'),('li','1999, bcrypt'),('li','2009 : arrivent'),('li','2012, LinkedIn'),('li','2015 : Argon2'),('li','Années 2020 :'),
  ('h','Fonctionnement détaillé'),('h3','Pourquoi SHA-256 seul ne suffit pas'),('li','les dictionnaires :'),('li','la force brute :'),('li','les tables arc-en-ciel :'),
  ('h3','Les trois parades'),('li','Le sel est aléatoire'),('li','La lenteur :'),('li','La mémoire (Argon2id'),('p','On y ajoute parfois'),
  ('h3','Comment fonctionne un code TOTP (Google Authenticator, Microsoft Authenticator…)'),('p','Le site et ton application'),('p','Toutes les 30 secondes'),('p','Comme le site et ton téléphone'),
  ('h3','Les passkeys (FIDO2/WebAuthn)'),('li','la clé privée ne quitte'),('li','le site ne garde'),('p','Pour te connecter'),('p','Point clé :'),
  ('h','Exemples concrets en code'),
  ('h3','a) Voir pourquoi SHA-256 seul est dangereux (Python)'),
  ('code','python import hashlib print(hashlib.sha256','le reconnaît instantanément','python',r'''import hashlib
print(hashlib.sha256(b"Soleil2024!").hexdigest())
# Toujours la même empreinte : un attaquant qui a précalculé ce mot de passe le reconnaît instantanément'''),
  ('h3','b) La bonne méthode, avec Argon2id (pip install argon2-cffi)'),
  ('code','python from argon2 import','si le mot de passe est faux)','python',r'''from argon2 import PasswordHasher

ph = PasswordHasher() # Argon2id, avec un sel aléatoire généré automatiquement
h = ph.hash("Soleil2024!")
print(h) # $argon2id$v=19$m=65536,t=3,p=4$<sel>$<empreinte>
print(ph.verify(h, "Soleil2024!")) # True (lève une exception si le mot de passe est faux)'''),
  ('p','Tu remarques que'),
  ('h3','c) En PHP, le langage de WordPress'),
  ('code','php $hash = password_hash','PASSWORD_ARGON2ID);','php',r'''$hash = password_hash($motDePasse, PASSWORD_DEFAULT); // bcrypt, sel compris
if (password_verify($saisie, $hash)) { /* connexion OK */ }
// Variante plus robuste :
password_hash($motDePasse, PASSWORD_ARGON2ID);'''),
  ('p','Il ne faut jamais utiliser'),
  ("h3","d) Coder soi-même un générateur TOTP, rien qu'avec la bibliothèque standard"),
  ('code','python import base64, hmac','avec ce secret','python',r'''import base64, hmac, hashlib, struct, time

def totp(secret_b32, periode=30, chiffres=6):
    cle = base64.b32decode(secret_b32.upper() + "=" * (-len(secret_b32) % 8))
    compteur = int(time.time()) // periode
    h = hmac.new(cle, struct.pack(">Q", compteur), hashlib.sha1).digest()
    decalage = h[-1] & 0x0F
    code = (struct.unpack(">I", h[decalage:decalage + 4])[0] & 0x7FFFFFFF) % 10**chiffres
    return str(code).zfill(chiffres)

print(totp("JBSWY3DPEHPK3PXP")) # le même code que l'application d'authentification, avec ce secret'''),
  ("h3","e) Vérifier si un mot de passe a déjà fuité, sans l'envoyer"),('p','Le service Have I Been Pwned'),
  ('code','python import hashlib, urllib.request','print(nb_fuites("Soleil2024!"))','python',r'''import hashlib, urllib.request

def nb_fuites(mdp):
    h = hashlib.sha1(mdp.encode()).hexdigest().upper()
    debut, fin = h[:5], h[5:]
    with urllib.request.urlopen(f"https://api.pwnedpasswords.com/range/{debut}") as r:
        for ligne in r.read().decode().splitlines():
            suffixe, nombre = ligne.split(":")
            if suffixe == fin:
                return int(nombre)
    return 0

print(nb_fuites("Soleil2024!"))'''),
  ('h','Usages réels et lien avec ton profil'),('p','Tes sites (homeocratie.com'),('p','Service client : une règle'),('p','Au quotidien :'),
  ('h','Pièges et idées reçues'),("li","« Plus c'est compliqué"),("li","« Le SMS, c'est de la 2FA"),('li','La lassitude des notifications'),("li","« Le hachage, c'est du chiffrement"),('li','Garder ses codes de secours'),
  ('h','Pour aller plus loin'),("li","Lire l'aide-mémoire"),("li","Faire l'exercice"),('li','Faire un audit'),
  ('h','❓ Question de révision (sur hier)'),('p','Demain, samedi 14'),
 ])

L['2026-11-14-seo-core-web-vitals'] = dict(
 date='2026-11-14', toc='SEO technique et Core Web Vitals',
 title="💾 Concept du jour (samedi 14/11) : le SEO technique et les Core Web Vitals",
 marks=[
  ('h','Définition'),('li','Le contenu :'),('li','La popularité :'),('li','Le technique :'),('p','Core Web Vitals (« signaux'),
  ("h","Un peu d'histoire"),('li','1998 :'),('li','2010 :'),('li','2014 :'),('li','2015-2016 :'),('li','Mai 2020 :'),('li','Mars 2024 :'),("p","Aujourd'hui, les seuils"),
  ('h','Comment ça marche, en détail'),("h3","A. Le parcours d'une page chez Google"),("li","L'exploration (crawl)"),('li','Le rendu :'),("li","L'indexation :"),('li','Le classement :'),
  ('h3','B. Les outils du SEO technique'),('p','robots.txt, à la racine'),
  ('code','User-agent: * Disallow:','Sitemap: https://reperes-sf.fr/sitemap.xml','text','User-agent: *\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\n\nSitemap: https://reperes-sf.fr/sitemap.xml'),
  ('p','⚠️ Disallow empêche'),('p','sitemap.xml : la liste'),('p','La balise canonical'),
  ('code','<link rel="canonical" href="https://disette.fr/chiffres/">','<link rel="canonical" href="https://disette.fr/chiffres/">','html','<link rel="canonical" href="https://disette.fr/chiffres/">'),
  ('p','<title> et'),('p','Une structure claire'),('p','Les données structurées'),('p','HTTPS, des redirections'),('p','hreflang, si'),
  ('h3','C. Les trois Core Web Vitals'),
  ('table',"Mesure Ce qu'elle mesure Bon À améliorer Mauvais --- --- --- --- ---",'0,1 à 0,25 > 0,25',["Mesure","Ce qu'elle mesure","Bon","À améliorer","Mauvais"],[
    ['LCP (Largest Contentful Paint)',"Le moment où le plus gros élément visible s'affiche (souvent l'image principale ou le titre)",'≤ 2,5 s','2,5 à 4 s','> 4 s'],
    ['INP (Interaction to Next Paint)','Le délai entre un clic, un appui ou une touche et la réaction visible de la page, sur toute la visite','≤ 200 ms','200 à 500 ms','> 500 ms'],
    ['CLS (Cumulative Layout Shift)','Le total des « sauts » imprévus de la mise en page','≤ 0,1','0,1 à 0,25','> 0,25']]),
  ('p','Point clé :'),('p','Données de terrain et données de labo'),
  ('h3','D. Les causes fréquentes et les remèdes'),('li','LCP lent :'),('li','INP mauvais'),('li','CLS élevé'),
  ('h','Exemple concret, à mettre sur reperes-sf.fr'),('p','a) Une image principale'),
  ('code','html <img src="/img/hero','fetchpriority="high">','html','<img src="/img/hero-sage-femme.avif" width="1200" height="600"\n     alt="Sage-femme consultant une fiche clinique" fetchpriority="high">'),
  ('p','b) Des données structurées'),
  ('code','html <script type="application/ld+json">','</script>','html',r'''<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "MedicalWebPage",
  "name": "Diabète gestationnel : repères pour la sage-femme",
  "about": { "@type": "MedicalCondition", "name": "Diabète gestationnel" },
  "audience": { "@type": "MedicalAudience", "audienceType": "Clinician" },
  "author": { "@type": "Person", "name": "Barbara", "jobTitle": "Sage-femme" },
  "lastReviewed": "2026-11-14"
}
</script>'''),
  ('p','Tu peux le vérifier'),('p','c) Mesurer tes vraies visites'),
  ('code','html <script type="module">','</script>','html',r'''<script type="module">
  import {onLCP, onINP, onCLS} from 'https://unpkg.com/web-vitals@4?module';
  onLCP(console.log);
  onINP(console.log);
  onCLS(console.log);
</script>'''),
  ('p','Ouvre la console'),('p','d) Petit bonus en Python'),
  ('code','python import requests','"ms CLS:", cls)','python',r'''import requests

for site in ["https://homeocratie.com", "https://disette.fr", "https://reperes-sf.fr"]:
    r = requests.get("https://www.googleapis.com/pagespeedonline/v5/runPagespeed",
                     params={"url": site, "strategy": "mobile"}, timeout=120).json()
    m = r.get("loadingExperience", {}).get("metrics", {})
    lcp = m.get("LARGEST_CONTENTFUL_PAINT_MS", {}).get("percentile")
    inp = m.get("INTERACTION_TO_NEXT_PAINT", {}).get("percentile")
    cls = m.get("CUMULATIVE_LAYOUT_SHIFT_SCORE", {}).get("percentile")
    cls = cls / 100 if cls is not None else None # l'API renvoie le CLS multiplié par 100
    print(site, "LCP:", lcp, "ms INP:", inp, "ms CLS:", cls)'''),
  ('p','(Si un site a trop peu'),
  ('h','Usages réels'),('li','Google Search Console'),('li','Les agences web'),("li","Dans les offres d'emploi"),
  ('h','Le lien avec ton profil'),('li','reperes-sf.fr : les sages-femmes'),('li','disette.fr : ses tableaux'),("li","Pour l'emploi : savoir dire"),
  ('h','Pièges et idées reçues'),
  ('h','Pour aller plus loin'),("li","Fais l'audit"),('li','Ajoute tes sites'),('li','Lis la documentation'),
  ("h","❓ Question de révision (leçon d'hier : mots de passe, hachage et 2FA)"),('p','Demain, dimanche'),
 ])

L['2026-11-15-support-client-itil'] = dict(
 date='2026-11-15', toc='Support client : ticketing, SLA et ITIL',
 title="🎧 Concept du dimanche 15 novembre : les outils de support client (ticketing, SLA et ITIL)",
 marks=[
  ('h','1. Définition'),('li','Le ticketing :'),('li','Le SLA (Service'),('li','ITIL (Information'),
  ('h','2. Origine et histoire'),('li','Fin des années 1980'),('li','ITIL v2'),('li','ITIL 4 (février 2019)'),('li','La propriété passe'),('li','🆕 ITIL (Version 5)'),('p','Côté outils'),
  ('h','3. Fonctionnement détaillé'),("h3","a) Le cycle de vie d'un ticket"),('p','b) Les canaux'),
  ('h3','c) Les niveaux de support (escalade)'),('li','N0, le self-service'),('li','N1, le premier contact'),('li','N2, les spécialistes'),("li","N3, l'expertise"),("p","On parle d'escalade"),
  ('h3','d) Les types de tickets selon ITIL (le vocabulaire qui revient en entretien)'),('li','Incident :'),('li','Demande de service :'),('li','Problème :'),('li','Changement :'),
  ('h3','e) La priorisation : impact × urgence'),
  ('table','Urgence haute Moyenne Basse --- --- --- ---','Faible P3 P4 P4',['','Urgence haute','Moyenne','Basse'],[
    ['Impact élevé','P1 critique','P2','P3'],['Moyen','P2','P3','P4'],['Faible','P3','P4','P4']]),
  ('p','Exemple de SLA associé'),
  ('h3','f) La famille SLA'),('li','SLA : le contrat'),('li','SLO (objective)'),('li','SLI (indicator)'),('li','OLA (Operational'),('li','UC (Underpinning'),('li','XLA (eXperience'),('p','⚠️ Point clé'),
  ('h3','g) Les indicateurs (KPI) du support'),('li','FRT (First'),('li','TTR / MTTR'),('li','FCR (First'),('li','CSAT :'),('li','NPS :'),('li','CES (Customer'),('li','Backlog :'),
  ('h','4. Exemple concret avec du code 🐍'),
  ('code','python from datetime import','# -> 2026-11-16 12:00:00','python',r'''from datetime import datetime, timedelta, time

OUVERTURE, FERMETURE = time(9), time(18)
JOURS_OUVRES = range(0, 5) # lundi=0 ... vendredi=4

def echeance_sla(debut: datetime, heures: float) -> datetime:
    """Ajoute heures ouvrées à debut (lun-ven, 9h-18h)."""
    restant = timedelta(hours=heures)
    t = debut
    while restant > timedelta(0):
        # hors jour ouvré ou après la fermeture -> lendemain 9h
        if t.weekday() not in JOURS_OUVRES or t.time() >= FERMETURE:
            t = datetime.combine(t.date() + timedelta(days=1), OUVERTURE)
            continue
        if t.time() < OUVERTURE: # avant l'ouverture -> 9h
            t = datetime.combine(t.date(), OUVERTURE)
        fin_journee = datetime.combine(t.date(), FERMETURE)
        dispo = fin_journee - t
        if restant <= dispo:
            return t + restant
        restant -= dispo
        t = fin_journee
    return t

ticket = datetime(2026, 11, 13, 17, 0) # vendredi 13/11 à 17h
print(echeance_sla(ticket, 4)) # -> 2026-11-16 12:00:00'''),
  ('p','Le ticket arrive'),('p','Les vrais outils'),('p','En SQL (leçon du 6/11)'),
  ('code','sql SELECT priorite,','GROUP BY priorite;','sql',r'''SELECT priorite,
       COUNT(*) AS nb_tickets,
       ROUND(100.0 * SUM(CASE WHEN resolu_le <= echeance THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_sla_respecte
FROM tickets
WHERE resolu_le IS NOT NULL
GROUP BY priorite;'''),
  ('h','5. Usages réels'),('li','Outils SaaS'),("li","ITSM d'entreprise"),('li','Open source :'),('li','Santé : les éditeurs'),('li','IA : tri'),
  ('h','6. Le lien avec ton profil 🎯'),('p','Postes visés'),('p','Pour tes sites : même seule'),('p','Certification :'),
  ('h','7. Pièges et idées reçues'),('li','⚠️ « ITIL est une norme. »'),("li","L'effet pastèque"),('li','Fermer pour faire du chiffre'),('li','Confondre réponse'),('li','Heures ouvrées ou calendaires'),('li','Le RGPD dans les tickets'),('li','Appliquer ITIL « au livre »'),
  ('h','8. Pour aller plus loin 🚀'),('li','Essaie GLPI'),('li','Prépare ITIL Foundation'),('li','Rédige 3 articles'),
  ("h","🧠 Question de révision (SEO et Core Web Vitals, leçon d'hier)"),('li','a) Quelle mesure'),('li','b) Pourquoi un score'),
  ('h','📅 Programme de la semaine du 16 au 22 novembre'),('li','Lundi 16 :'),('li','Mardi 17 :'),('li','Mercredi 18 :'),('li','Jeudi 19 :'),('li','Vendredi 20 :'),('li','Samedi 21 :'),('li','Dimanche 22 :'),('p','Bon dimanche !'),
 ])

L['2026-11-17-linux-ligne-de-commande'] = dict(
 date='2026-11-17', toc='Linux et la ligne de commande (bash, SSH)',
 title="💻 Concept du jour (mardi 17/11) : Linux et la ligne de commande (bash, SSH)",
 marks=[
  ('h','Définition'),('p','Le shell est'),('p','SSH (Secure Shell)'),
  ('h','Origine et histoire'),('li','1969 :'),('li','1983 :'),('li','1989 :'),('li','1991 :'),('li','1995 :'),('li','1999 :'),("p","Aujourd'hui, Linux fait"),
  ('h','Fonctionnement détaillé'),("h3","a) L'arborescence : « tout est fichier »"),
  ('table','Dossier Rôle --- ---',"dossier de l'administrateur",['Dossier','Rôle'],[
    ['/home/barbara (~)','ton dossier personnel'],['/etc','fichiers de configuration (serveur web, SSH…)'],['/var/log','journaux (logs)'],
    ['/var/www','sites web, souvent'],['/tmp','fichiers temporaires'],['/root',"dossier de l'administrateur"]]),
  ('p','Même les périphériques'),
  ('h3','b) Utilisateurs et permissions'),
  ('code','-rw-r--r-- 1 barbara www-data','wp-config.php','text','-rw-r--r-- 1 barbara www-data 5120 nov 17 09:00 wp-config.php'),
  ('p','→ 644'),('p','Valeurs classiques'),("p","L'administrateur s'appelle root."),
  ('h3','c) Les commandes de base'),
  ('code','bash pwd # où suis-je',"# le manuel de n'importe quelle commande",'bash',r'''pwd # où suis-je ?
ls -la # lister, y compris les fichiers cachés (.htaccess !)
cd /var/www # se déplacer ; cd .. = remonter ; cd ~ = chez moi
mkdir images # créer un dossier
cp a.txt b.txt # copier ; mv = déplacer/renommer
rm fichier.txt # supprimer DÉFINITIVEMENT (pas de corbeille)
cat / less fichier # afficher / lire page par page (q pour quitter)
tail -f error.log # suivre un log en direct
grep "404" access.log # chercher un texte
find . -name "*.php" -mtime -2 # fichiers .php modifiés depuis 2 jours
nano fichier # éditeur simple (Ctrl+O sauver, Ctrl+X quitter)
man ls # le manuel de n'importe quelle commande'''),
  ('h3','d) Les super-pouvoirs : pipes et redirections'),('li','| (pipe) envoie'),('li','> écrit dans un fichier'),('li','$PATH est la liste'),('li','Tab complète'),
  ('h3','e) SSH en détail'),('li','Ton client contacte'),('li','Le serveur présente'),('li','Une clé de session'),("li","Tu t'authentifies"),
  ('code','bash ssh-keygen -t ed25519','sans mot de passe à taper','bash',r'''ssh-keygen -t ed25519 -C "barbara@reperes-sf" # crée une paire de clés (mets une passphrase !)
ssh-copy-id utilisateur@monserveur.fr # dépose la clé PUBLIQUE sur le serveur
ssh utilisateur@monserveur.fr # connexion, sans mot de passe à taper'''),
  ('p','~/.ssh/id_ed25519 = clé privée'),('p','Transférer des fichiers'),('p','Un raccourci dans ~/.ssh/config :'),
  ('code','Host reperes HostName','IdentityFile ~/.ssh/id_ed25519','ssh','Host reperes\n    HostName monserveur.fr\n    User barbara\n    IdentityFile ~/.ssh/id_ed25519'),
  ('p','→ ensuite, ssh reperes suffit.'),
  ('h','Exemple concret : un petit script bash pour surveiller un site'),
  ('code','bash #!/bin/bash Bilan rapide','grep -c "wp-login.php" "$LOG"','bash',r'''#!/bin/bash
# Bilan rapide d'un site : espace disque, erreurs 404, IP les plus actives
LOG="/var/log/apache2/access.log" # chemin variable selon l'hébergeur

echo "=== Espace disque ==="
df -h /

echo "=== Top 10 des pages introuvables (404) ==="
awk '$9 == 404 {print $7}' "$LOG" | sort | uniq -c | sort -rn | head -10

echo "=== Top 5 des IP les plus actives ==="
awk '{print $1}' "$LOG" | sort | uniq -c | sort -rn | head -5

echo "=== Tentatives sur wp-login.php ==="
grep -c "wp-login.php" "$LOG"'''),
  ('p','Pour le lancer'),
  ('code','0 7 * /home/barbara/bilan.sh','bilan.txt 2>&1','text','0 7 * * * /home/barbara/bilan.sh >> /home/barbara/bilan.txt 2>&1'),
  ("p","(C'est la même syntaxe"),('p','La ligne awk'),
  ('h','Usages réels'),('li','Hébergement web :'),('li','WP-CLI permet'),('li','Git (leçon du 10/11)'),('li','Cloud et conteneurs'),('li','Santé : les serveurs'),
  ('h','Lien avec ton profil'),('li','Tes sites (homeocratie.com'),('li','Emplois support'),('li','Santé numérique :'),('li','Sur ton propre ordinateur'),
  ('h','Pièges et idées reçues'),
  ('h','Pour aller plus loin'),('li','OverTheWire'),('li','« The Linux Command Line »'),('li','ShellCheck :'),('p','Et installe WSL'),
  ('h','❓ Question de révision (leçon du 15/11 sur le support client)'),('li','Dans la matrice impact'),('li','Quelle différence fais-tu'),("li","Que mesure l'indicateur FCR"),
  ('p','📅 Demain'),('p','Bonne journée Barbara !'),
 ])

L['2026-11-18-cloud-hebergement'] = dict(
 date='2026-11-18', toc='Le cloud et l’hébergement web (IaaS, PaaS, SaaS, HDS, SecNumCloud)',
 title="☁️ Concept du jour (mercredi 18/11) : le cloud et l'hébergement web",
 marks=[
  ('h','Définition'),('p','La définition de référence'),('li','Libre-service à la demande'),('li','Accès réseau large'),('li','Mutualisation des ressources'),('li','Élasticité rapide'),('li','Service mesuré'),
  ('p','Elle définit aussi 3 modèles'),
  ('table','Modèle Tu loues… Tu gères… Exemples --- --- --- ---','un logiciel de ticketing',['Modèle','Tu loues…','Tu gères…','Exemples'],[
    ['IaaS (Infrastructure as a Service)','des machines virtuelles, du stockage, du réseau',"le système d'exploitation, les mises à jour, les logiciels, tes données",'AWS EC2, OVHcloud Public Cloud, Scaleway, Outscale'],
    ['PaaS (Platform as a Service)','une plateforme prête à exécuter ton code','ton application et tes données','Heroku, Google App Engine, Clever Cloud, Vercel'],
    ['SaaS (Software as a Service)','un logiciel complet, dans le navigateur','tes données et tes comptes utilisateurs','Gmail, Doctolib, Microsoft 365, un logiciel de ticketing']]),
  ('p','…et 4 modèles de déploiement'),
  ('h','Origine et histoire'),('li','Années 1960 :'),('li','Années 1990 :'),('li','2006 :'),('li','2007-2008 :'),('li','Années 2010 :'),('li','2016 :'),('li','2021 :'),
  ('h','Fonctionnement détaillé'),('h3','a) La virtualisation, le moteur du cloud'),('p','Les conteneurs (Docker'),
  ("h3","b) Les grandes familles d'hébergement web"),('li','Hébergement mutualisé :'),('li','VPS (Virtual Private Server)'),('li','Serveur dédié (bare metal)'),('li','Hébergement managé'),('li','Hébergement statique'),
  ('h3','c) Le modèle de responsabilité partagée'),
  ('table','Couche Sur site IaaS / VPS PaaS SaaS --- --- --- --- ---','datacenter Toi Fournisseur Fournisseur Fournisseur',['Couche','Sur site','IaaS / VPS','PaaS','SaaS'],[
    ["Données, comptes, droits d'accès",'Toi','Toi','Toi','Toi'],['Application','Toi','Toi','Toi','Fournisseur'],
    ["Système d'exploitation, mises à jour",'Toi','Toi','Fournisseur','Fournisseur'],['Virtualisation, matériel, datacenter','Toi','Fournisseur','Fournisseur','Fournisseur']]),
  ('h3','d) Régions, zones et facturation'),
  ('h','Exemple concret : un VPS WordPress « propre » dès le démarrage'),
  ('code','yaml #cloud-config','systemctl enable --now fail2ban','yaml',r'''#cloud-config
# Exécuté une seule fois, au premier démarrage du VPS
package_update: true
package_upgrade: true
packages:
  - nginx
  - php-fpm
  - php-mysql
  - mariadb-server
  - certbot
  - python3-certbot-nginx
  - fail2ban
  - ufw
  - unattended-upgrades # mises à jour de sécurité automatiques
users:
  - name: barbara
    groups: sudo
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    ssh_authorized_keys:
      - ssh-ed25519 AAAA...ta_cle_publique... barbara@pc
ssh_pwauth: false # connexion par mot de passe interdite : clé SSH obligatoire
disable_root: true
runcmd:
  - ufw allow OpenSSH
  - ufw allow 'Nginx Full' # ports 80 et 443
  - ufw --force enable
  - systemctl enable --now fail2ban'''),
  ('p','Ensuite, il te resterait'),
  ('h3','Mutualisé ou VPS pour tes sites ?'),('p','Le VPS devient intéressant'),
  ('h','Le cas de la santé : HDS et SecNumCloud'),('h3','HDS : une obligation légale'),('h3','SecNumCloud : le plus haut niveau de confiance'),
  ("p","Pourquoi c'est important : le Cloud Act."),('p','Où en est-on fin 2026 ?'),('li','Les offres qualifiées incluent'),('li','Cet automne,'),('li','Les offres « hybrides »'),("li","En janvier 2026, l'ANSSI"),
  ("p","Pour l'État, la loi SREN"),('p','👉'),
  ('h','Usages réels et lien avec ton profil'),('li','Hôpitaux et GHT'),('li','Logiciels de cabinet libéral'),('li','Support client / helpdesk'),('li','Fiches de poste'),('li','Tes adresses contact@'),
  ('h','Pièges et idées reçues'),
  ('h','Pour aller plus loin'),('li','Essaie un VPS'),('li','Lis la page SecNumCloud'),('li','Le document NIST'),
  ("h","❓ Question de révision (leçon d'hier sur Linux et la ligne de commande)"),('li','Que signifie la permission'),('li','Que fait la commande'),("li","Lors d'une connexion SSH"),
  ('p','📅 Demain'),('p','Bonne journée Barbara !'),
 ],
 addenda=[('Précision envoyée le 18/11', '2026-11-18-cloud-precision')])

L['2026-11-21-sauvegardes'] = dict(
 date='2026-11-21', toc='Les sauvegardes, la règle 3-2-1 et les rançongiciels',
 title="💾 Concept du jour (samedi 21/11) : les sauvegardes, la règle 3-2-1 et les rançongiciels",
 marks=[
  ('h','Définitions'),('li','Sauvegarde (backup)'),('li','Archivage :'),('li','Rançongiciel (ransomware)'),('li','PCA (Plan'),('li','PRA (Plan'),
  ('h','Origine et histoire'),('p','Le premier « rançongiciel »'),('p','En France, plusieurs hôpitaux'),('li','CH de Dax'),('li','CHSF de Corbeil'),('li','Armentières et Cannes'),('li','plus près de chez toi'),("p","La réponse de l'État"),
  ('h','Fonctionnement détaillé'),('h3','a) La règle 3-2-1 et sa version moderne 3-2-1-1-0'),('li','3 copies des données'),('li','sur 2 supports'),('li','dont 1 copie hors site'),
  ("p","Depuis l'arrivée des rançongiciels"),('li','+1 copie hors ligne'),('li','0 erreur à la vérification'),
  ('h3','b) Les types de sauvegarde'),
  ('table','Type Ce qui est copié Avantage Inconvénient --- --- --- ---','grossit chaque jour',['Type','Ce qui est copié','Avantage','Inconvénient'],[
    ['Complète','tout','restauration simple','lente, prend beaucoup de place'],
    ['Incrémentale',"ce qui a changé depuis la dernière sauvegarde, quelle qu'elle soit",'rapide, légère',"restauration = la complète + toute la chaîne d'incrémentales"],
    ['Différentielle','ce qui a changé depuis la dernière complète','restauration = la complète + 1 différentielle','grossit chaque jour']]),
  ('p','Les outils modernes'),('p','Pour la rotation'),
  ('h3','c) Les deux chiffres qui décident de tout : RPO et RTO'),('li','RPO (Recovery'),('li','RTO (Recovery'),('p','Exemple : pour un DPI'),('p','Plus ces chiffres'),
  ("h3","d) Le scénario type d'une attaque par rançongiciel"),('li','Entrée :'),('li','Déplacement latéral'),('li','Repérage et destruction'),('li','Exfiltration des données'),('li','Demande de rançon.'),("p","L'ANSSI et le ministère"),
  ('h','Exemple concret : sauvegarder reperes-sf.fr en 3-2-1'),
  ('code','bash #!/usr/bin/env bash','echo "Sauvegarde OK $DATE"','bash',r'''#!/usr/bin/env bash
# /usr/local/bin/sauvegarde-reperes.sh
set -euo pipefail # s'arrête à la moindre erreur

SITE=/var/www/reperes-sf
DUMP=/var/backups/reperes-sf
DATE=$(date +%F_%H%M)
export RESTIC_PASSWORD_FILE=/root/.restic-pass # mot de passe dans un fichier en chmod 600

mkdir -p "$DUMP"

# Export cohérent de la base de données WordPress
wp db export "$DUMP/db_$DATE.sql" --path="$SITE" --allow-root

# Copie n°2 : un disque local différent (2e support)
restic -r /mnt/disque-sauvegarde/restic backup "$SITE" "$DUMP" --tag reperes

# Copie n°3 : hors site, sur un stockage objet S3 avec Object Lock (immuable)
restic -r s3:https://s3.exemple-hebergeur.fr/sauvegardes-reperes backup "$SITE" "$DUMP" --tag reperes

# Rotation façon GFS sur la copie locale
restic -r /mnt/disque-sauvegarde/restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune

# Vérification de l'intégrité (le « 0 » de 3-2-1-1-0)
restic -r /mnt/disque-sauvegarde/restic check --read-data-subset=5%

find "$DUMP" -name 'db_*.sql' -mtime +3 -delete # nettoie les dumps locaux
echo "Sauvegarde OK $DATE"'''),
  ('p','Puis dans crontab -e'),('p','Le test de restauration'),
  ('code','bash restic -r /mnt/disque-sauvegarde/restic snapshots','--path=/var/www/test','bash',r'''restic -r /mnt/disque-sauvegarde/restic snapshots # liste des points de restauration
restic -r /mnt/disque-sauvegarde/restic restore latest --target /tmp/test-restau
wp db import /tmp/test-restau/var/backups/reperes-sf/db_*.sql --path=/var/www/test'''),
  ('p','Garde le mot de passe restic'),('p','Sur un hébergement mutualisé'),
  ('h','Usages réels'),('li','Hôpitaux :'),('li','HDS : la certification'),('li','RGPD (article 32)'),('li','NIS 2 :'),('li','Support N1/N2 :'),
  ('h','Le lien avec ton profil'),('li','Sage-femme et Référente DPI'),('li','Tes sites (reperes-sf.fr'),
  ('h','Pièges et idées reçues'),
  ('h','Pour aller plus loin'),("li","Le guide de l'ANSSI"),('li','La page du programme CaRE'),('li','Exercice pratique'),
  ('h','❓ Question de révision'),('p','📅 Demain'),('p','Bon samedi Barbara !'),
 ])

L['2026-11-22-accessibilite'] = dict(
 date='2026-11-22', toc='L’accessibilité numérique (WCAG 2.2, RGAA, European Accessibility Act)',
 title="💾 Concept informatique du jour — L'accessibilité numérique (WCAG 2.2, RGAA, European Accessibility Act)",
 marks=[
  ('h','1. Définition'),('li','handicap visuel'),('li','handicap auditif'),('li','handicap moteur'),('li','handicap cognitif'),('li','et les limites liées'),("p","On l'abrège souvent"),
  ('h','2. Origine et histoire'),('li','1997 :'),('li','1999 : WCAG 1.0.'),('li','2008 :'),('li','2018 :'),('li','5 octobre 2023'),('li','Une version WCAG 3'),('li','En France, la loi du 11 février 2005'),("li","L'European Accessibility Act"),
  ('h','3. Fonctionnement détaillé : les 4 principes « POUR »'),('li','Perceptible :'),('li','Utilisable :'),('li','Compréhensible :'),('li','Robuste :'),
  ('p','Nouveautés de WCAG 2.2'),('li','2.4.11 Focus'),('li','2.5.7 Mouvements'),('li','2.5.8 Taille'),('li','3.2.6 Aide'),('li','3.3.7 Saisie'),('li','3.3.8 Authentification'),('li','Le critère 4.1.1'),
  ("h3","Le rôle central du HTML sémantique et de l'arbre d'accessibilité"),('li','un rôle (bouton'),('li','un nom accessible'),('li','un état (coché'),("p","C'est cet arbre"),('p','ARIA (attributs'),
  ('h','4. Exemple concret avec du code'),
  ('code','html <div class="btn"','obligatoire en rouge</p>','html',r'''<div class="btn" onclick="envoyer()">Envoyer</div>
<img src="courbe-rciu.png">
<input type="text" placeholder="Email">
<p style="color:#aaa">Champ obligatoire en rouge</p>'''),
  ('p','Les problèmes :'),('p','✅ Accessible :'),
  ('code','html <html lang="fr">','<button type="submit">Envoyer</button>','html',r'''<html lang="fr">
...
<img src="courbe-rciu.png"
     alt="Courbe de croissance fœtale : poids estimé sous le 3e percentile à 32 SA">
<img src="deco-vague.svg" alt=""> <!-- image décorative : alt vide, le lecteur d'écran l'ignore -->

<label for="email">Adresse e-mail (obligatoire)</label>
<input id="email" type="email" autocomplete="email" required
       aria-describedby="email-aide">
<p id="email-aide">Exemple : prenom@domaine.fr</p>

<button type="submit">Envoyer</button>'''),
  ('code','css / Ne jamais supprimer','outline-offset: 2px; }','css',r'''/* Ne jamais supprimer le contour de focus sans le remplacer */
:focus-visible {
  outline: 3px solid #1a4fd6;
  outline-offset: 2px;
}'''),
  ('p','Ce que lit NVDA'),
  ('h','5. Usages réels'),('li','Tester :'),('li','Les obligations en France'),('li','En santé : Doctolib'),
  ('h','6. Lien avec ton profil'),("li","reperes-parents.fr s'adresse"),("li","reperes-sf.fr et l'outil RCIU"),('li','En tant que Référente DPI'),('li','En entretien pour'),('li','Juridiquement,'),
  ('h','7. Pièges et idées reçues'),('li','« Un plugin'),('li','« Lighthouse affiche 100'),("li","« C'est seulement"),('li','alt="image"'),('li','outline: none dans'),('li','Accessibilité ≠ conformité'),
  ('h','8. Pour aller plus loin'),('li','Installe NVDA'),('li','Lis le RGAA 4.1.2'),('li','Le MOOC gratuit'),
  ('h','🧠 Question de révision (sauvegardes, leçon du 21/11)'),('li','a) Sa stratégie'),('li','b) Que veut dire'),('li','c) Bonus'),('p','À demain pour'),
 ],
 links=[
  ('5 octobre 2023 : WCAG 2.2','WCAG 2.2','https://www.w3.org/WAI/standards-guidelines/wcag/fr'),
  ("Le RGAA (Référentiel",'RGAA','https://accessibilite.numerique.gouv.fr/'),
  ("c'est l'Arcom qui",'Arcom','https://www.arcom.fr/nous-connaitre/nos-missions/garantir-le-pluralisme-et-la-cohesion-sociale/les-droits-des-personnes-handicapees/accessibilite-des-sites-et-des-services-numeriques'),
  ('Installe NVDA','NVDA','https://www.nvaccess.org/'),
  ('passe-la dans WAVE','WAVE','https://wave.webaim.org/'),
  ('Lis le RGAA 4.1.2','RGAA 4.1.2','https://accessibilite.numerique.gouv.fr/methode/criteres-et-tests/'),
  ('Ce qui change avec le RGAA 5','Ce qui change avec le RGAA 5','https://design.numerique.gouv.fr/articles/2026-11-03-rgaa5/'),
  ('la certification Opquast','Opquast','https://www.opquast.com/'),
 ])
