# -*- coding: utf-8 -*-
"""Repères de mise en forme des fiches du 23/11 au 27/11."""
L = {}

SERVEUR_MJS = r'''// serveur.mjs → lancer avec : node serveur.mjs
import { createServer } from "node:http";
createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
  res.end(JSON.stringify({ message: "Bonjour Barbara", chemin: req.url }));
}).listen(3000, () => console.log("Serveur sur http://localhost:3000"));'''

VERIF_SITES = r'''// verif-sites.mjs → node verif-sites.mjs
const sites = [
  "https://reperes-sf.fr/",
  "https://reperes-parents.fr/",
  "https://homeocratie.com/",
  "https://disette.fr/",
];
const resultats = await Promise.all(sites.map(async (url) => {
  const debut = performance.now();
  try {
    const rep = await fetch(url, { redirect: "follow" });
    return `${rep.status} ${url} (${Math.round(performance.now() - debut)} ms)`;
  } catch (e) {
    return `ERREUR ${url} : ${e.message}`;
  }
}));
console.log(resultats.join("\n"));'''

EVENT_LOOP = r'''console.log("1");
setTimeout(() => console.log("3 (minuteur)"), 0);
Promise.resolve().then(() => console.log("2b (microtâche)"));
console.log("2");
// Affiche : 1, 2, 2b (microtâche), 3 (minuteur)'''

NPM_CMDS = r'''mkdir mon-api && cd mon-api
npm init -y                 # crée package.json
npm install express         # ajoute une dépendance (dans node_modules/)
npm install -D eslint       # dépendance de développement uniquement
npm run start               # lance un script défini dans package.json
npx cowsay "Bonjour"        # exécute un outil sans l'installer globalement'''

DOCKER_BASIC = r'''docker run --rm hello-world                 # premier test
docker run -d -p 8080:80 --name web nginx   # un serveur web sur http://localhost:8080
docker ps                                   # conteneurs actifs
docker logs -f web                          # journaux en direct (précieux en support !)
docker exec -it web sh                      # ouvrir un shell DANS le conteneur
docker stop web && docker rm web            # arrêter et supprimer
docker images                               # images présentes'''

DOCKERFILE = r'''FROM node:22-alpine          # image de base légère avec Node 22 LTS
WORKDIR /app
COPY package*.json ./        # d'abord les dépendances (meilleur cache)
RUN npm ci --omit=dev        # installe exactement ce que dit package-lock.json
COPY . .
USER node                    # ne pas tourner en root
EXPOSE 3000
CMD ["node", "serveur.mjs"]'''

DOCKER_BUILD = r'''docker build -t reperes-api:1.0 .
docker run -d -p 3000:3000 reperes-api:1.0'''

COMPOSE = r'''services:
  db:
    image: mariadb:11
    environment:
      MARIADB_DATABASE: wp
      MARIADB_USER: wp
      MARIADB_PASSWORD: ${DB_PASSWORD}  # lu depuis un fichier .env, hors Git
      MARIADB_RANDOM_ROOT_PASSWORD: "1"
    volumes:
      - db_data:/var/lib/mysql
  wordpress:
    image: wordpress:6-php8.3-apache
    depends_on: [db]
    ports:
      - "127.0.0.1:8080:80"  # accessible seulement depuis ta machine
    environment:
      WORDPRESS_DB_HOST: db  # le nom du service sert de nom DNS !
      WORDPRESS_DB_USER: wp
      WORDPRESS_DB_PASSWORD: ${DB_PASSWORD}
      WORDPRESS_DB_NAME: wp
    volumes:
      - ./wp-content:/var/www/html/wp-content
volumes:
  db_data:'''

PYTHON_RCF = r'''# Matrice de confusion FICTIVE d'une IA de détection d'anomalie du RCF
VP, FN = 45, 5     # 50 vrais cas : 45 détectés, 5 manqués
FP, VN = 95, 855   # 950 non-cas : 95 fausses alertes
sensibilite = VP / (VP + FN)   # 0.90
specificite = VN / (VN + FP)   # 0.90
vpp = VP / (VP + FP)           # 0.32 !
print(f"Sensibilité {sensibilite:.0%}, spécificité {specificite:.0%}, VPP {vpp:.0%}")'''

NET_CMDS = r'''ip a                              # mes interfaces et mes adresses IP (cherche "inet")
ip route                          # ma passerelle ("default via ...")
curl -4 ifconfig.me               # mon IP PUBLIQUE, celle que voit Internet (≠ IP privée !)
dig +short reperes-sf.fr          # DNS : nom -> IP du serveur
ping -c 4 reperes-sf.fr           # la machine répond-elle ? (ICMP)
traceroute reperes-sf.fr          # les routeurs traversés (sudo apt install traceroute)
ss -tlnp                          # quels ports MON PC écoute (TCP, en écoute, numérique, programme)
curl -sv https://disette.fr -o /dev/null 2>&1 | grep -E "Connected|SSL|HTTP/"'''

PORTS_MJS = r'''// ports.mjs : node ports.mjs
import net from "node:net";
const test = (host, port) => new Promise(res => {
  const s = net.connect({ host, port, timeout: 3000 });
  s.on("connect", () => { s.destroy(); res(`${host}:${port} OUVERT`); });
  s.on("timeout", () => { s.destroy(); res(`${host}:${port} pas de réponse`); });
  s.on("error", e => res(`${host}:${port} ${e.code}`));
});
const r = await Promise.all([80, 443, 22, 3306].map(p => test("reperes-sf.fr", p)));
console.log(r.join("\n"));'''

L['2026-11-23-nodejs'] = dict(
 date='2026-11-23', toc='JavaScript côté serveur avec Node.js et npm',
 title="💾 Concept informatique du jour : JavaScript côté serveur avec Node.js et npm",
 marks=[
  ('h','1. Définition'),
  ('h','2. Origine et histoire'),
  ('li','1995 :'),('li','2008 :'),('li','2009 :'),('li','2010 :'),('li','2014-2015 :'),
  ('li','2016 :'),('li','2018 :'),('li','2020 :'),('p','Le rythme des versions'),
  ('h','3. Fonctionnement détaillé'),
  ('h3','a) Un seul fil, mais non bloquant.'),
  ('p','Ton code JavaScript'),('p','Pour une image'),('p','Petit test'),
  ('code','js console.log("1")','// Affiche : 1, 2, 2b (microtâche), 3 (minuteur)','javascript',EVENT_LOOP),
  ('p','Le code synchrone'),
  ('h3','b) Les modules.'),('li','CommonJS,'),('li','ES Modules,'),
  ('h3','c) npm et le fichier package.json.'),('p','Le fichier package.json'),
  ('code','bash mkdir mon-api','npx cowsay "Bonjour"','bash',NPM_CMDS),
  ('p','node_modules/ contient'),('p','Versionnage sémantique'),
  ('h','4. Exemples concrets'),
  ('h3','a) Un mini serveur web en 8 lignes, sans aucune dépendance :'),
  ('code','js // serveur.mjs','http://localhost:3000"));','javascript',SERVEUR_MJS),
  ('p','Ouvre http://localhost:3000/patients'),
  ('h3','b) Un outil directement utile pour toi : vérifier que tes sites répondent.'),
  ('code','js // verif-sites.mjs','console.log(resultats.join("\\n"));','javascript',VERIF_SITES),
  ('p','Les 4 requêtes'),
  ('h','5. Usages réels'),('li','Back-ends et API'),('li','Outillage du web front'),
  ('li','WordPress :'),('li','Applications de bureau'),('li','Santé :'),
  ('h','6. Lien avec ton profil'),('li','Support N2'),('li','reperes-sf.fr :'),('li','En entretien :'),
  ('h','7. Pièges et idées reçues'),
  ('li','❌ « Node est un langage.'),('li','❌ « Un seul thread,'),
  ('li','⚠️ La chaîne d\'approvisionnement'),('li','⚠️ Ne jamais lancer sudo'),
  ('li','⚠️ Ne mets jamais de secrets'),
  ('h','8. Pour aller plus loin'),
  ('li','nodejs.org/learn'),('li','Exercice :'),('li','Express'),
  ('h','❓ Question de révision (accessibilité, leçon d\'hier)'),
 ])

L['2026-11-24-docker'] = dict(
 date='2026-11-24', toc='Docker et les conteneurs',
 title="💾 Concept informatique du jour : Docker et les conteneurs",
 marks=[
  ('h','1. Définition'),
  ('h','2. Origine et histoire'),
  ('li','1979 :'),('li','2000 :'),('li','2004 :'),('li','2006-2008 :'),
  ('li','Mars 2013 :'),('li','2014 :'),('li','2015 :'),('li','2020-2022 :'),('li','2021 :'),
  ('h','3. Fonctionnement détaillé'),
  ('h3','a) Conteneur ≠ machine virtuelle'),('p','Une VM émule'),('p','Conséquence :'),
  ('h3','b) Les briques du noyau'),('li','Namespaces :'),('li','cgroups :'),('li','Capabilities,'),
  ('h3','c) Image, couches et registre'),('p','Une image est un modèle'),
  ('h3','d) Les commandes de base (le lien avec ta leçon Linux est direct)'),
  ('code','bash docker run --rm hello-world','docker images # images présentes','bash',DOCKER_BASIC),
  ('h','4. Exemples concrets'),
  ('p','Exemple 1 : emballer'),
  ('code','dockerfile FROM node:22-alpine','CMD ["node", "serveur.mjs"]','dockerfile',DOCKERFILE),
  ('code','bash docker build -t reperes-api:1.0 .','docker run -d -p 3000:3000 reperes-api:1.0','bash',DOCKER_BUILD),
  ('p',"Remarque l'ordre"),
  ('p','Exemple 2 : un WordPress'),
  ('code','yaml services:','volumes: db_data:','yaml',COMPOSE),
  ('p','docker compose up -d'),('p','Note que WORDPRESS_DB_HOST'),
  ('h','5. Usages réels'),('li','Développement :'),('li','CI/CD :'),('li','Production :'),('li','Santé :'),
  ('h','6. Lien avec ton profil'),('li','Support N2 et déploiement'),('li',"Entretien d'embauche"),
  ('li','Tes sites :'),('li','Sécurité et RGPD'),
  ('h','7. Pièges et idées reçues'),
  ('li',"⚠️ « Un conteneur, c'est une petite VM."),('li','⚠️ Perte de données'),
  ('li','⚠️ Le tag :latest'),('li',"⚠️ Secrets dans l'image"),
  ('li','⚠️ Le pare-feu contourné'),('li','⚠️ Tourner en root'),('li','⚠️ Images non officielles'),
  ('h','8. Pour aller plus loin'),
  ('li','Play with Docker'),('li','docs.docker.com'),('li','Exercice : installe Docker Desktop'),
  ('h','❓ Question de révision (Node.js, leçon d\'hier)'),
 ])

L['2026-11-25-ia-sante-ai-act'] = dict(
 date='2026-11-25', toc="L'IA en santé et l'AI Act européen",
 title="💾 Concept informatique du jour : l'IA en santé et l'AI Act européen",
 marks=[
  ('h','1. Définition'),
  ('h','2. Origine et histoire'),
  ('li','Années 1970 :'),('li','2012 :'),('li','2011-2018 :'),('li','2018 :'),
  ('li','2022-2023 :'),('li','Avril 2021 :'),('li','19 novembre 2025 :'),
  ('h','3. Fonctionnement détaillé'),
  ('h3','a) Comment une IA médicale « apprend » (apprentissage supervisé)'),
  ('p','On rassemble des données'),('li','Sensibilité ='),('li','Spécificité ='),
  ('li','VPP (valeur prédictive'),('li','AUC (aire'),('p','Validation externe'),
  ('h3','b) Les 4 niveaux de risque de l\'AI Act'),
  ('table','Niveau Exemples Conséquence --- --- ---','Aucune obligation spécifique',
   ['Niveau','Exemples','Conséquence'],[
    ['🚫 Inacceptable (art. 5)',
     'notation sociale, manipulation exploitant la vulnérabilité, reconnaissance des émotions au travail ou à l\'école ; depuis l\'Omnibus, les applis de « nudification »',
     'Interdit depuis le 2 février 2025'],
    ['🔴 Haut risque (art. 6, annexes I et III)',
     'dispositifs médicaux intégrant de l\'IA, triage des patients aux urgences et des appels d\'urgence, accès aux prestations sociales, recrutement',
     'Gestion des risques, qualité des données, documentation technique, journalisation, contrôle humain, marquage CE, enregistrement dans une base de l\'UE'],
    ['🟡 Risque limité / transparence (art. 50)',
     'chatbots, contenus générés (deepfakes)',
     'Informer la personne qu\'elle parle à une IA et marquer les contenus générés'],
    ['🟢 Minimal',
     'filtres anti-spam, correcteur orthographique',
     'Aucune obligation spécifique'],
   ]),
  ('p','À part : les modèles'),
  ('h3','c) Le calendrier actuel (après l\'Omnibus)'),
  ('li','1er août 2024 :'),('li','2 février 2025 :'),('li','2 août 2025 :'),
  ('li','2 décembre 2027 :'),('li','2 août 2028 :'),('p','Sanctions :'),
  ('h3','d) La double réglementation des dispositifs médicaux'),('p','Un logiciel d\'IA'),
  ('h3','e) Les acteurs'),('p','Le fournisseur'),
  ('h','4. Exemple concret'),
  ('p','Le scénario :'),('p','Avant d\'acheter'),('p','Petit calcul en Python'),
  ('code','python Matrice de confusion','print(f"Sensibilité {sensibilite:.0%}, spécificité {specificite:.0%}, VPP {vpp:.0%}")','python',PYTHON_RCF),
  ('p','Avec 90 % de sensibilité'),
  ('h','5. Usages réels aujourd\'hui'),
  ('li','Imagerie :'),('li','Documentation :'),('li','DIM/PMSI :'),
  ('li','Prédiction :'),('li','Logistique :'),('li','Recherche :'),
  ('h','6. Le lien avec ton profil'),
  ('p','Référente DPI'),('p','Recommandations françaises'),
  ('li','Le guide HAS « Premières clefs'),('li','Le guide HAS-CNIL'),
  ('p','Tes sites :'),('p','En entretien, la phrase'),
  ('h','7. Pièges et idées reçues'),
  ('li','⚠️ « Précision de 95 % »'),('li','⚠️ Biais :'),('li','⚠️ Dérive'),
  ('li','⚠️ Biais d\'automatisation'),('li','⚠️ « L\'AI Act interdit'),("li","⚠️ « Le haut risque, c'est pour 2026 »"),
  ('li','⚠️ Un LLM grand public'),
  ('h','8. Pour aller plus loin'),
  ('li','has-sante.fr'),('li','artificialintelligenceact.eu'),('li','Formation gratuite'),
  ('h','❓ Question de révision (Docker, leçon d\'hier)'),
  ('h','📅 Programme des 7 prochains jours'),
  ('li','Jeudi 26/11'),('li','Vendredi 27/11'),('li','Samedi 28/11'),
  ('li','Dimanche 29/11'),('li','Lundi 30/11'),('li','Mardi 1/12'),('li','Mercredi 2/12'),
 ])

L['2026-11-26-reseaux-tcpip'] = dict(
 date='2026-11-26', toc='Les réseaux, TCP/IP, adresses IP, ports et VPN',
 title="💾 Concept informatique du jour : les réseaux, TCP/IP, adresses IP, ports et VPN",
 marks=[
  ('h','1. Définition'),
  ('li',"l'adresse IP :"),('li','le port :'),('li','TCP ou UDP :'),('li','le VPN :'),
  ('h','2. Origine et histoire'),
  ('li','1969 :'),('li','1974 :'),('li','1er janvier 1983 :'),('p','Côté français,'),
  ('p','IPv4 donne environ'),('p','Les VPN se développent'),
  ('h','3. Fonctionnement détaillé'),
  ('h3','a) Les couches.'),('p','Le modèle TCP/IP en compte 4.'),
  ('table','Couche TCP/IP Rôle Exemples Équivalent OSI --- --- --- ---','Ethernet, Wi-Fi, adresses MAC 1-2',
   ['Couche TCP/IP','Rôle','Exemples','Équivalent OSI'],[
    ['Application',"ce que veut l'utilisateur",'HTTP(S), DNS, SSH, SMTP, HL7','5-6-7'],
    ['Transport','de port à port, fiabilité','TCP, UDP','4'],
    ['Internet','de machine à machine, routage','IP, ICMP (ping)','3'],
    ['Accès réseau','le câble, le Wi-Fi','Ethernet, Wi-Fi, adresses MAC','1-2'],
   ]),
  ('p','Chaque couche encapsule'),
  ('h3','b) Les adresses IP.'),
  ('li','IPv4 :'),('li','Masque / CIDR :'),('li','Adresses privées'),
  ('li','NAT :'),('li','DHCP :'),('li','Passerelle (gateway)'),('li','DNS (leçon du 2/11)'),('li','IPv6 :'),
  ('h3','c) Les ports et le transport.'),
  ('p','Un port est un nombre'),
  ('table','Port Service --- ---','2575 HL7 v2 en MLLP',
   ['Port','Service'],[
    ['22','SSH (ta leçon Linux)'],
    ['25 / 587',"SMTP, l'envoi de mail"],
    ['53','DNS'],
    ['80 / 443','HTTP / HTTPS'],
    ['3306','MySQL/MariaDB (la base de WordPress)'],
    ['3389','RDP, le bureau à distance Windows'],
    ['104 ou 11112',"DICOM, l'imagerie médicale"],
    ['2575','HL7 v2 en MLLP (on en reparle le 30/11)'],
   ]),
  ('p',"TCP, c'est le recommandé"),('p',"UDP, c'est la carte postale."),
  ('p','Le couple IP + port'),
  ('h3','d) Le VPN.'),('p','Ton PC établit'),
  ('h','4. Exemple concret (dans ton terminal Ubuntu)'),
  ('code','bash ip a #','grep -E "Connected SSL HTTP/"','bash',NET_CMDS),
  ('p','Ce dernier curl'),('p','Et en Node.js'),
  ('code','js // ports.mjs','console.log(r.join("\\n"));','javascript',PORTS_MJS),
  ('p','Normalement, 80 et 443'),("p","⚠️ Ne teste ainsi"),
  ('p','Le lien avec ton EADDRINUSE'),
  ('h','5. Usages réels'),
  ('li','Support N1/N2 hospitalier'),('li','Hôpital :'),('li','Télétravail et astreinte'),('li','Tes sites :'),
  ('h','6. Lien avec ton profil'),
  ('h','7. Pièges et idées reçues'),
  ('li','« Le ping ne répond pas'),('li','127.0.0.1 (localhost)'),
  ('li','IP privée et IP publique'),('li','« Un VPN me rend anonyme »'),
  ('li','« Une IP, c\'est un site »'),('li','Port ouvert ne veut pas dire faille'),
  ('h','8. Pour aller plus loin'),
  ('li','Le MOOC de l\'ANSSI'),('li','Installer Wireshark'),('li','S\'entraîner au calcul'),
  ('h','❓ Question de révision (IA en santé et AI Act, leçon d\'hier)'),
 ])

LDAPSEARCH = r'''ldapsearch -H ldaps://dc01.chu-exemple.local \
  -D "bdemaestri@chu-exemple.local" -W \
  -b "OU=Maternite,DC=chu-exemple,DC=local" \
  "(&(objectClass=user)(memberOf=CN=GG_DPI_SagesFemmes,OU=Groupes,DC=chu-exemple,DC=local))" \
  sAMAccountName mail'''

LDAP3 = r'''from ldap3 import Server, Connection, ALL

serveur = Server("ldaps://dc01.chu-exemple.local", get_info=ALL)
conn = Connection(serveur, user="bdemaestri@chu-exemple.local",
                  password="********", auto_bind=True)
conn.search("OU=Maternite,DC=chu-exemple,DC=local",
            "(&(objectClass=user)(lockoutTime>=1))",
            attributes=["sAMAccountName", "lockoutTime"])
for entree in conn.entries:
    print(entree.sAMAccountName, entree.lockoutTime)'''

L['2026-11-27-ad-ldap-sso'] = dict(
 date='2026-11-27', toc='Active Directory, LDAP et SSO',
 title="💾 Concept informatique du jour : Active Directory, LDAP et SSO",
 marks=[
  ('h','1. Définition'),
  ('li','LDAP (Lightweight'),('li','Active Directory (AD)'),('li','Le SSO (Single Sign-On,'),
  ('p','Pour faire simple'),
  ('h','2. Origine et histoire'),
  ('li','1988 :'),('li','1993 : Tim Howes'),('li','Kerberos naît'),
  ('li','2000 :'),('li','Avec le cloud'),('li','Les protocoles de SSO'),
  ('h','3. Fonctionnement détaillé'),
  ('h3','a) L\'arbre LDAP'),('p','Un annuaire est un arbre.'),
  ('code','CN=Barbara De Maestri','DC=chu-exemple,DC=local','text',
   'CN=Barbara De Maestri,OU=Sages-femmes,OU=Maternite,DC=chu-exemple,DC=local'),
  ('li','DC (Domain Component)'),('li','OU (Organizational Unit)'),('li','CN (Common Name)'),
  ('p','Chaque objet porte des attributs'),
  ('h3','b) Les ports à connaître (lien avec la leçon d\'hier)'),
  ('li','389 :'),('li','636 :'),('li','88 :'),('li','3268 :'),('li','53 :'),
  ('h3','c) Une ouverture de session Windows dans un domaine (Kerberos simplifié)'),
  ('li','1. Tu tapes'),('li','2. Le poste demande'),('li','3. Quand tu ouvres'),
  ("li","4. L'application vérifie"),('p','Les tickets durent'),
  ('h3','d) Groupes et GPO'),('p','On ne donne pas des droits'),
  ('h3','e) Le SSO web : SAML et OpenID Connect'),
  ('p','Pour les applications web'),
  ('li',"1. Tu ouvres l'application"),("li","2. Tu t'authentifies"),
  ('li',"3. L'IdP renvoie"),("li","4. L'application fait confiance"),
  ('p','Les boutons « Se connecter avec Google »'),
  ("h3","f) L'e-SSO hospitalier"),('p','Beaucoup de vieux logiciels'),
  ('h','4. Exemple concret'),
  ('p','Interroger un annuaire'),
  ('code','bash ldapsearch','sAMAccountName mail','bash',LDAPSEARCH),
  ('p','Traduction :'),
  ('p','La même chose en Python'),
  ('code','python from ldap3 import Server','print(entree.sAMAccountName, entree.lockoutTime)','python',LDAP3),
  ('p','Ce script liste'),
  ('p','Commandes utiles sur un poste Windows'),
  ('li','whoami /groups'),('li','gpresult /r'),('li','klist :'),('li','nltest /dsgetdc'),
  ('h','5. Usages réels'),
  ('li','Création, modification et départ'),('li','Synchronisation :'),
  ('li','Microsoft 365 :'),('li','Gestion des identités (IAM)'),
  ('h','6. Lien avec ton profil'),
  ('li','Référente DPI :'),('li','Support N1/N2 :'),('li','Tes sites :'),
  ('h','7. Pièges et idées reçues'),
  ('li','« LDAP et AD, c\'est pareil »'),('li',"L'horloge :"),
  ('li',"« La relation d'approbation"),('li','Verrouillages en boucle'),
  ('li','LDAP sur le port 389'),('li','Le SSO concentre le risque'),
  ('h','8. Pour aller plus loin'),
  ('li',"Lire le guide de l'ANSSI"),('li','Monter un petit laboratoire'),
  ('li','Préparer la certification'),
  ('h','❓ Question de révision (réseaux, leçon d\'hier)'),
 ])
