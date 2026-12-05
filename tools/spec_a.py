# -*- coding: utf-8 -*-
# Spécification de mise en forme des fiches (partie A : 2/11 -> 10/11).
# Chaque fiche : texte source (src/<id>.md, texte tel qu'envoyé, sans mise en forme),
# + repères de structure (titres, paragraphes, listes, blocs de code, tableaux).

L = {}

L['2026-11-02-dns'] = dict(
 date='2026-11-02', toc='Le DNS (Domain Name System)',
 title="💾 Concept du jour : le DNS (Domain Name System)",
 marks=[
  ('h','Définition'),('h','Origine et histoire'),('p','Un vestige de cette époque'),
  ('h','Fonctionnement détaillé'),('p','Les acteurs :'),
  ('li','Le résolveur stub'),('li','Le résolveur récursif'),('li','Les serveurs racine'),('li','Les serveurs du TLD'),('li','Les serveurs faisant autorité pour ton domaine'),
  ('p',"Le trajet d'une requête pour www.disette.fr :"),
  ('li','Ton navigateur regarde son cache'),('li','Le résolveur interroge la racine'),('li','Il interroge .fr'),('li','Il interroge ces serveurs'),('li','Le résolveur garde la réponse'),
  ('p','Tout ça prend souvent'),('p',"Les principaux enregistrements (records) d'une zone :"),
  ('table','Type Rôle --- ---',"émettre un certificat HTTPS pour le domaine",['Type','Rôle'],[
    ['A','associe un nom à une adresse IPv4'],['AAAA','associe un nom à une adresse IPv6'],
    ['CNAME','crée un alias vers un autre nom (www vers disette.fr)'],
    ['MX','indique le ou les serveurs qui reçoivent les e-mails du domaine, avec une priorité'],
    ['TXT','contient du texte libre : SPF, vérifications Google, DKIM, DMARC…'],
    ['NS','désigne les serveurs faisant autorité pour la zone'],
    ['SOA','sert de fiche d\'identité à la zone (serveur principal, numéro de série, délais)'],
    ['CAA','liste les autorités de certification autorisées à émettre un certificat HTTPS pour le domaine']]),
  ('h','Exemple concret'),
  ('code','bash dig disette.fr A +short','de la racine à la réponse','bash',r'''dig disette.fr A +short # l'adresse IPv4 du site
dig disette.fr MX +short # les serveurs de messagerie
dig disette.fr TXT +short # SPF, vérifications…
dig disette.fr NS +short # les serveurs qui font autorité sur la zone
dig +trace www.disette.fr # tout le trajet, de la racine à la réponse'''),
  ('p','Sous Windows sans WSL'),
  ('code','exemple.fr. 3600 IN A 203.0.113.10','rua=mailto:dmarc@exemple.fr"','dns',r'''exemple.fr. 3600 IN A 203.0.113.10
www 3600 IN CNAME exemple.fr.
exemple.fr. 3600 IN MX 10 mx1.hebergeur.net.
exemple.fr. 3600 IN TXT "v=spf1 include:_spf.hebergeur.net ~all"
_dmarc 3600 IN TXT "v=DMARC1; p=quarantine; rua=mailto:dmarc@exemple.fr"'''),
  ('p','Le nombre 3600 est le TTL'),
  ('h','Usages réels'),('li',"Faire pointer un nom de domaine"),('li','Configurer la messagerie.'),('li',"Prouver qu'un domaine"),('li','Répartir la charge'),('li','Filtrer :'),
  ('h','Lien avec ton profil'),('p','Pour les emplois qui mêlent'),('p','Dans la santé, les établissements'),
  ('h','Pièges et idées reçues'),('li','« La propagation DNS prend 48 h »'),('li','Un CNAME à la racine'),('li','DNSSEC ne chiffre rien.'),('li','Il ne faut pas confondre registrar'),('li',"Un domaine qu'on laisse expirer"),('li','« C\'est toujours le DNS »'),
  ('h','Pour aller plus loin'),('li','Le fanzine illustré'),('li','Lance dig +trace'),('li','Le site Internet.nl'),
  ('h',"🧠 Question d'échauffement"),('p','À demain pour HTML'),
 ])

L['2026-11-03-html-css-js'] = dict(
 date='2026-11-03', toc='HTML, CSS et JavaScript, le trio du web',
 title="💾 Leçon du mardi 3 novembre : HTML, CSS et JavaScript, le trio du web",
 marks=[
  ('p','Chaque page web repose'),('li','HTML donne la structure'),('li','CSS gère la présentation'),('li','JavaScript apporte le comportement'),
  ('p','Une comparaison anatomique'),
  ('h','Origine et histoire'),('p','CSS (Cascading Style Sheets) a été proposé'),('p','JavaScript a été créé'),
  ('h','Comment ça marche en détail'),('li',"Le DNS donne l'adresse IP"),('li','Le serveur renvoie un fichier HTML.'),('li','Il télécharge les fichiers CSS'),('li','Il combine les deux'),('li','Il exécute le JavaScript'),
  ('p','Deux mots importants'),('li','La cascade :'),('li',"L'héritage :"),
  ('h',"Exemple concret : un mini-calculateur d'âge gestationnel"),
  ('code','html <!DOCTYPE html>','</body> </html>','html',r'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Calcul d'âge gestationnel</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 30rem; margin: 2rem auto; padding: 0 1rem; }
    .carte { background: #f4f0fa; border-radius: 12px; padding: 1.5rem; }
    label { display: block; margin-bottom: .5rem; font-weight: 600; }
    button { background: #6b3fa0; color: white; border: none; padding: .6rem 1.2rem; border-radius: 8px; cursor: pointer; }
    button:hover { background: #4e2c78; }
    #resultat { margin-top: 1rem; font-size: 1.1rem; }
  </style>
</head>
<body>
  <main class="carte">
    <h1>Âge gestationnel</h1>
    <form id="formulaire">
      <label for="ddr">Date des dernières règles</label>
      <input type="date" id="ddr" required>
      <button type="submit">Calculer</button>
    </form>
    <p id="resultat" aria-live="polite"></p>
  </main>
  <script>
    const JOUR = 24 * 60 * 60 * 1000;
    document.getElementById("formulaire").addEventListener("submit", (e) => {
      e.preventDefault(); // empêche le rechargement de la page
      const [a, m, j] = document.getElementById("ddr").value.split("-").map(Number);
      const ddr = new Date(a, m - 1, j); // les mois commencent à 0 en JavaScript !
      const aujourdhui = new Date();
      aujourdhui.setHours(0, 0, 0, 0);
      const jours = Math.round((aujourdhui - ddr) / JOUR);
      const sa = Math.floor(jours / 7), reste = jours % 7;
      const terme = new Date(ddr.getTime() + 287 * JOUR);
      document.getElementById("resultat").textContent =
        `${sa} SA + ${reste} j — terme théorique (41 SA) : ${terme.toLocaleDateString("fr-FR")}`;
    });
  </script>
</body>
</html>'''),
  ('p',"Ce qu'on voit dans ce code :"),('li','Du HTML sémantique :'),('li','Du CSS :'),('li','Du JavaScript :'),
  ('p','⚠️ Cet exemple est pédagogique'),
  ('h','Usages réels'),('li','Tes sites (homeocratie.com'),('li','Les outils de santé en ligne'),('li','Le service client :'),('li','Au-delà du web'),
  ('h','Le lien avec ton profil'),
  ('h','Pièges et idées reçues'),('li','« HTML est un langage de programmation. »'),('li','« Java et JavaScript'),('li','Des <div> partout'),('li','Les dates en JavaScript'),('li','La sécurité :'),('li','Tout ce qui tourne en JavaScript'),
  ('h','Pour aller plus loin'),('li','MDN Web Docs'),('li','Ouvre les outils de développement'),('li','Passe une page de tes sites'),
  ('h',"🧠 Question de révision sur le DNS (la leçon d'hier)"),('p','Demain, on passe à PHP'),
 ])

L['2026-11-04-php-wordpress'] = dict(
 date='2026-11-04', toc='PHP et WordPress',
 title="💾 Le concept du jour : PHP et WordPress",
 marks=[
  ('h','Définitions'),('p','WordPress est un CMS'),
  ('h','Origine et histoire'),('li','1994-1995 :'),('li','1997-1998 :'),('li','2004, PHP 5'),('li','2015, PHP 7'),('li','2020, PHP 8'),('li','Actualité : PHP 8.6'),
  ('p','Côté WordPress :'),('li','2003 :'),('li','2018, WordPress 5.0'),('li','2026 : WordPress 7.0'),('li','Poids actuel'),
  ('h','Comment ça marche, étape par étape'),('li','Le DNS (la leçon de lundi)'),('li','Apache, le serveur web'),('li','PHP exécute WordPress.'),('li','WordPress interroge la base'),('li','Il choisit le bon modèle'),('li','Il exécute « la Boucle »'),('li','Tout au long de ces étapes'),('li','PHP renvoie du HTML pur'),
  ('p','Ce processus se répète'),
  ('h','Un exemple concret : ta première mini-extension'),
  ('code','php <?php /** Plugin Name','return $contenu; } );','php',r'''<?php
/**
 * Plugin Name: Rappel urgence
 * Description: Affiche un encadré avec les numéros d'urgence via [rappel_urgence].
 * Version: 1.0
 */

// Sécurité : on interdit l'accès direct au fichier
if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

function rs_rappel_urgence( $atts ) {
    // Attributs par défaut, modifiables : [rappel_urgence titre="..."]
    $atts = shortcode_atts( array( 'titre' => 'En cas d\'urgence' ), $atts );

    // esc_html() neutralise tout code malveillant glissé dans le titre
    $titre = esc_html( $atts['titre'] );

    return '<div class="rappel-urgence">'
        . '<strong>' . $titre . '</strong><br>'
        . 'SAMU : 15 · Numéro européen : 112 · Sourds et malentendants : 114'
        . '</div>';
}
add_shortcode( 'rappel_urgence', 'rs_rappel_urgence' );

// Exemple de FILTRE : ajouter une mention à la fin de chaque article
add_filter( 'the_content', function ( $contenu ) {
    if ( is_single() ) {
        $contenu .= '<p><em>Ces informations ne remplacent pas une consultation.</em></p>';
    }
    return $contenu;
} );'''),
  ('p',"Ce qu'il faut retenir de ce code :"),('li',"Le commentaire d'en-tête"),('li','add_shortcode relie'),('li',"add_filter('the_content'"),('li','esc_html() est fondamental.'),('li','Le préfixe rs_'),
  ('h','Usages réels'),('li','Les sites vitrines'),("li","L'e-commerce"),('li','Les grandes institutions'),('li','D\'autres outils en PHP'),
  ('h','Le lien avec ton profil'),('li','Pour l\'emploi :'),('li','Pour tes sites : tu peux'),('li','Pour la santé : la leçon'),
  ('h','Pièges et idées reçues'),('li','« WordPress, c\'est juste pour les blogs. »'),('li','« WordPress n\'est pas sécurisé. »'),('li','La version de PHP compte'),('li','WordPress.com et WordPress.org'),('li','Modifier directement le thème'),('li','Afficher sa version de WordPress'),
  ('h','Pour aller plus loin'),('li','Tester sans risque'),('li','Apprendre PHP'),('li','Suivre l\'actualité'),
  ('h',"🧠 Question de révision (leçon d'hier : HTML, CSS, JavaScript)"),('p','Demain, on parle de l\'HDS'),
 ],
 addenda=[('Précision (22/11)', '2026-11-04-wp-precision')])

L['2026-11-05-hds-rgpd'] = dict(
 date='2026-11-05', toc='HDS et RGPD en santé',
 title="Concept du jour : l'hébergement de données de santé (HDS) et le RGPD en santé 🏥🔐",
 marks=[
  ('h','1. Définition'),('li','Le RGPD (Règlement'),('li',"L'HDS, c'est une obligation"),
  ('h','2. Origine et histoire'),('li','2002 :'),('li','2018 : l\'agrément'),('li','26 avril 2024'),('li','La suite : une v2.1'),
  ('h','3. Fonctionnement détaillé'),('p','Les 6 activités HDS.'),
  ('li','Mise à disposition des locaux'),('li','Infrastructure matérielle'),('li','Infrastructure virtuelle'),('li',"Plateforme d'hébergement"),('li','Administration et exploitation'),('li','Sauvegarde externalisée'),
  ('p','Le certificat est valable 3 ans'),('p','Ce que le RGPD ajoute pour la santé :'),
  ('li','Article 9 :'),('li','Registre des traitements'),('li','AIPD (analyse'),('li','DPO (délégué'),('li','Violation de données'),('li','Durée de conservation'),('li','Secret professionnel'),
  ('h',"4. Exemple concret (avec du code, pour faire le lien avec le PHP d'hier)"),
  ('code','php <?php // La clé secrète','toujours le même pseudonyme','php',r'''<?php
// La clé secrète est stockée hors du code (variable d'environnement)
$secret = getenv('CLE_PSEUDO');
$nir = '2850575123456'; // numéro fictif
$pseudo = hash_hmac('sha256', $nir, $secret);
echo $pseudo; // ex. 9f2c… la même patiente donne toujours le même pseudonyme'''),
  ('p','Le même NIR donne'),
  ('h','5. Usages réels'),('p','Le Health Data Hub'),('p','Côté sanctions'),
  ('h','6. Lien avec ton profil'),('p','Emplois : HDS et RGPD'),
  ('h','7. Pièges et idées reçues'),('li','« C\'est chiffré'),('li','« J\'ai le consentement'),('li','Envoyer une photo'),('li','Une professionnelle qui garde'),('li','« Stocké en France'),
  ('h','8. Pour aller plus loin'),('li','Le guide RGPD'),('li','Le MOOC gratuit'),('li','La FAQ HDS'),
  ('h',"❓ Révision d'hier (PHP et WordPress)"),
 ])

L['2026-11-06-sql'] = dict(
 date='2026-11-06', toc='SQL (avec des exemples de dossiers de consultation)',
 title="🗃️ Concept du jour : le SQL (avec des exemples de dossiers de consultation)",
 marks=[
  ('h','1. Définition'),('h','2. Origine et histoire'),('h','3. Fonctionnement détaillé'),
  ("p","Les familles d'instructions :"),('li','DDL (définition)'),('li','DML (manipulation)'),('li','DCL (droits)'),('li','TCL (transactions)'),
  ('p','Une requête SELECT s\'écrit'),
  ('h','4. Exemple concret : un mini-dossier de consultation'),
  ('code','sql CREATE TABLE patiente',"'Suivi mensuel');",'sql',r'''CREATE TABLE patiente (
  id INT PRIMARY KEY,
  nom VARCHAR(80),
  date_naissance DATE
);

CREATE TABLE consultation (
  id INT PRIMARY KEY,
  patiente_id INT NOT NULL,
  date_consult DATE NOT NULL,
  terme_sa INT, -- terme en semaines d'aménorrhée
  motif VARCHAR(120),
  FOREIGN KEY (patiente_id) REFERENCES patiente(id)
);

INSERT INTO patiente VALUES
  (1, 'Exemple A', '1992-04-12'),
  (2, 'Exemple B', '1988-09-30');

INSERT INTO consultation VALUES
  (10, 1, '2026-10-05', 12, 'Échographie T1'),
  (11, 1, '2026-11-02', 16, 'Suivi mensuel'),
  (12, 2, '2026-11-03', 28, 'Suivi mensuel');'''),
  ('p','(Données fictives'),('p','Requêtes types :'),
  ('code','sql -- Les consultations après 24 SA','WHERE id = 11;','sql',r'''-- Les consultations après 24 SA, les plus récentes d'abord
SELECT p.nom, c.date_consult, c.terme_sa
FROM consultation c
JOIN patiente p ON p.id = c.patiente_id
WHERE c.terme_sa > 24
ORDER BY c.date_consult DESC;

-- Nombre de consultations par patiente
SELECT p.nom, COUNT(*) AS nb
FROM patiente p
JOIN consultation c ON c.patiente_id = p.id
GROUP BY p.nom
HAVING COUNT(*) >= 2;

-- Patientes sans aucune consultation (LEFT JOIN)
SELECT p.nom
FROM patiente p
LEFT JOIN consultation c ON c.patiente_id = p.id
WHERE c.id IS NULL;

-- Corriger une ligne : TOUJOURS avec un WHERE
UPDATE consultation SET motif = 'Suivi mensuel T2' WHERE id = 11;'''),
  ('p','Les jointures :'),
  ('h','5. Usages réels'),('h','6. Lien avec ton profil'),
  ('h','7. Pièges et idées reçues'),('li','UPDATE ou DELETE sans WHERE'),('li','Injection SQL :'),('li',"NULL n'est pas 0"),('li','« SQL = MySQL »'),('li','Données de santé : avec'),
  ('h','8. Pour aller plus loin'),('li','Pratique gratuite'),('li','Notions suivantes'),('li','Défi pratique'),
  ('h',"9. Question de révision (sur la leçon d'hier : HDS et RGPD en santé)"),('p','Demain (samedi 7)'),
 ])

L['2026-11-07-llm'] = dict(
 date='2026-11-07', toc='Les LLM : tokens, entraînement et hallucinations',
 title="Concept du jour : les LLM — tokens, entraînement et hallucinations",
 marks=[
  ('h','Origine et histoire'),('li','2017 :'),('li','2018–2019 :'),('li','2020 :'),('li','2022–2023 :'),
  ('p','Une distinction importante'),
  ('h','Les tokens : ce que le modèle manipule'),
  ('code','text sage - femme','text sage - femme','text','sage\n-\nfemme'),
  ('p','Le découpage exact'),('p','Chaque token possède'),('p','Les tokens servent aussi à mesurer'),('li','la quantité de texte envoyée'),('li','la quantité de texte produite'),('li','la fenêtre de contexte'),('p','Attention : une grande fenêtre'),
  ('h','Comment le modèle apprend'),('h3','Le pré-entraînement'),
  ('code','text Le navigateur reçoit une page…','text Le navigateur reçoit une page…','text','Le navigateur reçoit une page…'),
  ('p','Le modèle calcule'),('p','Nuance essentielle'),
  ('h3','Le post-entraînement'),('li','RLHF :'),('li','DPO :'),('p','Ces étapes peuvent'),
  ('h3','Le Transformer et l’attention'),('p','« La sage-femme échange'),('p','Comprendre à qui'),('p','Les différentes couches'),
  ('h','L’inférence : quand tu poses une question'),('p','La génération suit une boucle :'),('li','Traiter le contexte'),('li','Calculer les probabilités des tokens suivants.'),('li','Choisir un token.'),('li','L’ajouter au texte'),
  ('p','La température est'),('li','une température plus élevée'),('li','une température basse les rend'),('p','Une température basse n’est'),('p','Autre distinction utile'),
  ('h','Les hallucinations : une réponse crédible, mais fausse'),('p','Plusieurs mécanismes'),('li','des informations absentes'),('li','une question ambiguë'),('li','la production d’une réponse plausible'),('li','une mauvaise utilisation'),('p','Une référence inventée'),('p','En santé, les conséquences'),
  ('h','Exemple concret pour tes sites'),
  ('code','text Rédige un paragraphe','professionnel et accessible.','text','Rédige un paragraphe de 80 mots sur le suivi postnatal, avec un ton professionnel et accessible.'),
  ('p','Le modèle peut fournir'),
  ('code','text À partir du document fourni uniquement','ne la complète pas.','text',"À partir du document fourni uniquement, rédige un paragraphe sur le suivi postnatal.\nPour chaque recommandation, indique le passage qui la justifie.\nSi une information n'est pas dans le document, ne la complète pas."),
  ('p','Cela réduit certains risques'),('p','Le RAG, ou'),('p','Voici enfin le principe'),
  ('code','python contexte = tokenize(','texte = detokenize(contexte)','python',r'''contexte = tokenize("Explique le HDS en une phrase :")
while len(contexte) < limite:
    probabilites = modele.predire(contexte)
    prochain_token = choisir(probabilites)
    if prochain_token == TOKEN_FIN:
        break
    contexte.append(prochain_token)
texte = detokenize(contexte)'''),
  ('h','Usages liés à ton profil'),('li','reformuler une page WordPress'),('li','expliquer une requête SQL'),('li','résumer une documentation'),('li','préparer des réponses de support'),('li','structurer un document'),
  ('p','Pour évaluer un outil'),('p','Le lien avec jeudi'),
  ('h','Pièges et idées reçues'),('li','« Il cite une source'),('li','« Trois réponses identiques'),('li','« Une recherche web'),('li','« Plus grand signifie'),('li','« Une réponse prudente'),
  ('h','Pour aller plus loin'),('p','Petit exercice sans données'),
  ('h','❓ Révision d’hier : SQL'),('p','Demain : HTTPS'),
 ])

L['2026-11-08-https-certificats'] = dict(
 date='2026-11-08', toc='HTTPS, certificats et repérage de l’hameçonnage',
 title="Concept du jour : HTTPS, les certificats et le repérage de l’hameçonnage 🔒",
 marks=[
  ('h','Définition'),('li','Confidentialité :'),('li','Intégrité :'),('li','Authentification du serveur :'),('p','Le certificat TLS relie'),
  ('h','Origine et histoire'),('li','Dans les années 1990'),('li','En 1999, TLS 1.0'),('li','En 2015, Let’s Encrypt'),('li','En 2018, TLS 1.3'),('p','Actualité :'),
  ('h','Comment fonctionne TLS ?'),('h3','Deux familles de mécanismes cryptographiques'),('p','La cryptographie symétrique'),('p','Nuance importante'),
  ('h3','La négociation TLS 1.3, en simplifié'),('li','ClientHello :'),('li','ServerHello :'),('li','Les deux côtés peuvent'),('li','Le serveur envoie notamment'),('li','Le navigateur vérifie le certificat et la signature.'),('li','Les messages de fin'),('li','Des clés dérivées'),
  ('p','Les clés secrètes résultent'),
  ('h3','La chaîne de confiance'),('li','les noms de domaine couverts'),('li','une clé publique ;'),('li','des dates de début'),('li','l’identité de l’émetteur'),
  ('p','Le navigateur vérifie une chaîne :'),('li','Une autorité racine'),('li','Cette racine a signé'),('li','L’intermédiaire a signé'),('p','Il vérifie notamment'),('p','Les journaux Certificate'),
  ('h3','DV, OV et EV'),('li','DV — validation'),('li','OV — validation'),('li','EV — validation'),('p','Ces niveaux ne correspondent'),
  ('h','Exemple concret pour tes sites'),
  ('code','bash openssl s_client','-ext subjectAltName','bash',r'''openssl s_client -connect reperes-sf.fr:443 -servername reperes-sf.fr </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName'''),
  ('p','Cette commande affiche'),('li','subject :'),('li','issuer :'),('li','notBefore et notAfter'),('li','subjectAltName :'),('p','C’est une inspection'),
  ('code','bash sudo certbot --apache','sudo certbot renew --dry-run','bash','sudo certbot --apache -d homeocratie.com -d www.homeocratie.com\nsudo certbot renew --dry-run'),
  ('p','La première commande'),
  ('h3','HSTS : empêcher le retour à HTTP'),
  ('code','http Strict-Transport-Security','includeSubDomains','http','Strict-Transport-Security: max-age=31536000; includeSubDomains'),
  ('p','Ici, la durée'),
  ('h','Hameçonnage : pourquoi le cadenas ne suffit pas'),('p','Un escroc contrôlant'),
  ('h3','Lire le domaine correctement'),
  ('code','text https://ameli.fr.example.net/login','text https://ameli.fr.example.net/login','text','https://ameli.fr.example.net/login'),
  ('p','Le nom d’hôte complet'),
  ('code','text https://example.net/ameli.fr/connexion','text https://example.net/ameli.fr/connexion','text','https://example.net/ameli.fr/connexion'),
  ('p','Ici, ameli.fr se trouve'),
  ('h3','Les autres signaux d’alerte'),('li','Une urgence inhabituelle'),('li','Une demande inattendue'),('li','Un nom d’expéditeur'),('li','Une pièce jointe'),('li','Des caractères trompeurs'),
  ('p','Le réflexe le plus sûr'),
  ('h3','Et la double authentification ?'),('p','Les passkeys, ou clés'),('p','Pour les SMS frauduleux'),
  ('h','Les usages réels, notamment en santé'),('p','En santé, les certificats'),('p','Le lien avec jeudi'),
  ('h','Le lien avec ton profil'),('li','le renouvellement automatique'),('li','les domaines couverts'),('li','la redirection de HTTP'),('li','la présence éventuelle'),('p','Selon la ressource'),('p','En support technique'),('p','En santé, savoir expliquer'),
  ('h','Les pièges à retenir'),('li','« HTTPS garantit'),('li','« HTTPS protège une fois'),('li','« HTTPS cache tout'),('li','« Un avertissement'),
  ('h','Pour aller plus loin'),('li','SSL Labs'),('li','crt.sh'),('li','Phishing Quiz'),('li','Le calendrier de Let’s Encrypt'),
  ('h','❓ Révision d’hier : les LLM'),
  ('h','Le programme du 9 au 15 novembre 📅'),('li','Lundi 9 :'),('li','Mardi 10 :'),('li','Mercredi 11 :'),('li','Jeudi 12 :'),('li','Vendredi 13 :'),('li','Samedi 14 :'),('li','Dimanche 15 :'),
 ])

L['2026-11-09-api-rest-fhir'] = dict(
 date='2026-11-09', toc='API REST, JSON et HL7 FHIR',
 title="Concept du jour : les API REST, le format JSON et HL7 FHIR, la langue commune des logiciels de santé 🔌",
 marks=[
  ('h','1. Définition'),('p','Une API REST passe'),('p','FHIR (Fast Healthcare'),
  ('h','2. Origine et histoire'),('li','1987 :'),('li','2000 : Roy Fielding'),('li','Début des années 2000'),('li','2011 :'),
  ('h','3. Fonctionnement détaillé'),('li','GET pour lire'),('li','POST pour créer'),('li','PUT pour remplacer'),('li','DELETE pour supprimer'),
  ('p','Le serveur répond avec un code de statut :'),('li','200 :'),('li','201 :'),('li','400 :'),('li','401 :'),('li','403 :'),('li','404 :'),('li','500 :'),
  ('p','REST est sans état'),('p','FHIR découpe la santé'),('li','Patient ;'),('li','Practitioner'),('li','Encounter'),('li','Observation (une mesure'),('li','Condition ('),('li','MedicationRequest'),
  ('p','Chaque donnée est codée'),
  ('h','4. Exemple concret : une consultation de sage-femme'),
  ('code','http GET https://serveur-fhir','Accept: application/fhir+json','http','GET https://serveur-fhir.exemple.fr/Patient/123\nAccept: application/fhir+json'),
  ('p','Pour enregistrer une tension'),
  ('code','json { "resourceType"','} } ] }','json','__JSON__'),
  ('p','On envoie ce JSON'),('p','Compare avec la table SQL'),('p','Voici un petit test en JavaScript'),
  ('code','javascript fetch(','?.family)));','javascript',r'''fetch("https://hapi.fhir.org/baseR4/Patient?_count=3", {
  headers: { Accept: "application/fhir+json" }
})
  .then(r => r.json())
  .then(bundle => bundle.entry.forEach(e =>
    console.log(e.resource.id, e.resource.name?.[0]?.family)));'''),
  ('h','5. Usages réels'),('p','Logiciels de cabinet,'),('p','En dehors de la santé'),
  ('h','6. Lien avec ton profil'),('p','Emploi :'),('p','Service client :'),
  ('h','7. Pièges et idées reçues'),('li','« Une API, c’est une base'),('li','« Avec FHIR'),('li','« Le JSON, c’est sécurisé'),('li','Ne mets jamais de vraies'),('li','On confond souvent 401'),
  ('h','8. Pour aller plus loin'),('li','Parcourir la spécification'),('li','Explorer le cadre'),('li','Installer l’outil'),
  ('h','❓ Révision d’hier : HTTPS et certificats'),
  ('h','Le programme ajusté de la semaine 📅'),('li','Mardi 10 :'),('li','Mercredi 11 :'),('li','Jeudi 12 :'),('li','Vendredi 13 :'),('li','Samedi 14 :'),('li','Dimanche 15 :'),
 ])

L['2026-11-10-git-github'] = dict(
 date='2026-11-10', toc='Git et GitHub',
 title="💾 Concept du jour : Git et GitHub, pour garder l’historique de tes sites web",
 marks=[
  ('h','1. Définition'),('p','GitHub est un service'),('p','Les deux ne sont pas'),
  ('h','2. Origine et histoire'),('li','2005 :'),('li','2008 :'),('li','2018 :'),('li','2020 :'),
  ('h','3. Fonctionnement détaillé'),('p','Les trois zones :'),('li','le répertoire de travail'),('li','la zone de préparation'),('li','l’historique : les commits'),
  ('p','Le commit est un instantané'),('p','L’empreinte du commit'),('p','Les branches sont'),('p','Le dépôt distant'),('p','Décentralisé signifie'),
  ('h','4. Exemple concret : suivre les versions du thème enfant de reperes-sf.fr'),
  ('code','bash Configuration, une seule fois','git push -u origin main','bash',r'''# Configuration, une seule fois
git config --global user.name "Barbie Maestria"
git config --global user.email "ton-adresse@exemple.fr"

# Démarrer le suivi
cd mon-theme-enfant
git init
git add style.css functions.php
git commit -m "Version initiale du thème enfant"

# Une modification plus tard
git status # qu'est-ce qui a changé ?
git diff # le détail ligne par ligne
git add style.css
git commit -m "Couleur des titres alignée sur la charte"

# Tester une idée sans risque
git switch -c test-menu # nouvelle branche
# ... modifications, commits ...
git switch main
git merge test-menu # on garde l'idée

# Revenir en arrière
git log --oneline # liste des versions
git restore --source=a3f9c2e style.css # récupère l'ancienne version d'un fichier

# Envoyer sur GitHub (après avoir créé un dépôt vide sur le site)
git remote add origin https://github.com/ton-compte/theme-reperes-sf.git
git push -u origin main'''),
  ('p','Pour un site WordPress, crée aussi'),
  ('code','wp-config.php wp-content/uploads/ *.log .env','wp-config.php wp-content/uploads/ *.log .env','gitignore','wp-config.php\nwp-content/uploads/\n*.log\n.env'),
  ('h','5. Usages réels'),('li','Presque tous les logiciels modernes'),('li','GitHub Pages héberge'),('li','GitHub Actions lance'),('li','Les Issues servent'),('li','Des rédacteurs'),
  ('h','6. Lien avec ton profil'),('p','Ta recherche d’emploi'),('p','La santé : les spécifications'),
  ('h','7. Pièges et idées reçues'),
  ('h','8. Pour aller plus loin'),('li','Lire Pro Git'),('li','Jouer à Learn Git'),('li','T’entraîner'),
  ('h','🧠 Question de révision (leçon d’hier)'),('p','Demain, on verra Python'),
 ])
