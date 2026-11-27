💾 **Concept informatique du jour : Active Directory, LDAP et SSO**
*(2e jour du programme. Demain : le PMSI vu côté informatique.)*

**1. Définition**
Dans un hôpital, il y a des milliers de personnes, de postes, d'imprimantes et d'applications. Il faut un endroit unique qui dit **qui est qui**, et **qui a le droit de faire quoi**. C'est l'**annuaire**.
- **LDAP** (*Lightweight Directory Access Protocol*) est le **protocole** qui permet d'interroger et de modifier un annuaire. C'est une langue commune, comme SQL pour les bases de données.
- **Active Directory (AD)** est l'**annuaire de Microsoft**, présent dans la quasi-totalité des hôpitaux et des entreprises. Il parle LDAP. Il authentifie aussi les utilisateurs avec **Kerberos** et pilote les postes Windows avec les **GPO** (stratégies de groupe).
- Le **SSO** (*Single Sign-On*, authentification unique) permet de **s'identifier une seule fois** pour accéder ensuite à plusieurs applications sans retaper son mot de passe.

Pour faire simple : l'annuaire est le registre du personnel. LDAP est la façon de le consulter. AD est le registre de Microsoft, avec son service de badges (Kerberos). Le SSO, c'est le badge qui ouvre toutes les portes autorisées.

**2. Origine et histoire**
- **1988** : l'UIT (Union internationale des télécommunications) publie la norme **X.500**, un annuaire mondial très complet mais lourd, qui repose sur toute la pile réseau OSI.
- **1993** : Tim Howes (université du Michigan), Steve Kille et Wengyik Yeong publient **LDAP** (RFC 1487), une version « allégée » d'accès à X.500 qui fonctionne directement sur TCP/IP. La version **LDAPv3** arrive en 1997, puis est consolidée en 2006 (RFC 4510 et suivantes).
- **Kerberos** naît au **MIT** dans le cadre du projet Athena, dans les années 1980. Son nom vient du chien à trois têtes qui garde les Enfers (Cerbère) : le client, le serveur et le tiers de confiance. La version 5 est publiée en 1993 (RFC 1510).
- **2000** : Microsoft lance **Active Directory** avec Windows 2000 Server. AD réunit LDAP, Kerberos et DNS en un seul produit et s'impose partout.
- Avec le cloud apparaît **Azure Active Directory**, renommé **Microsoft Entra ID** en 2023. Il sert à se connecter à Microsoft 365 et aux applications SaaS.
- Les protocoles de SSO web suivent : **SAML 2.0** (2005), **OAuth 2.0** (2012, RFC 6749) puis **OpenID Connect** (2014). Pro Santé Connect, que tu as vu le 12/11, repose justement sur OpenID Connect.

**3. Fonctionnement détaillé**

*a) L'arbre LDAP*
Un annuaire est un **arbre**. Chaque objet (une personne, un groupe, un ordinateur) a un « chemin » unique appelé **DN** (*Distinguished Name*) :
```
CN=Barbara De Maestri,OU=Sages-femmes,OU=Maternite,DC=chu-exemple,DC=local
```
- **DC** (*Domain Component*) : les morceaux du nom de domaine (chu-exemple.local).
- **OU** (*Organizational Unit*) : des dossiers, par exemple les services ou les sites.
- **CN** (*Common Name*) : l'objet lui-même.
Chaque objet porte des **attributs** : `sAMAccountName` (l'identifiant de connexion, par exemple `bdemaestri`), `mail`, `memberOf` (ses groupes), `userAccountControl` (compte actif ou désactivé), etc.

*b) Les ports à connaître (lien avec la leçon d'hier)*
- **389** : LDAP (en clair, ou chiffré via StartTLS)
- **636** : LDAPS (LDAP sur TLS)
- **88** : Kerberos
- **3268** : catalogue global d'AD (recherche dans toute la forêt)
- **53** : DNS. Sans DNS, pas d'AD : les postes trouvent les contrôleurs de domaine grâce à des enregistrements DNS spéciaux (SRV).

*c) Une ouverture de session Windows dans un domaine (Kerberos simplifié)*
1. Tu tapes ton identifiant et ton mot de passe sur un poste du service.
2. Le poste demande un **TGT** (*Ticket Granting Ticket*, un « ticket pour obtenir des tickets ») au **contrôleur de domaine**, le serveur qui héberge AD. Le mot de passe ne circule jamais : il sert de clé pour prouver ton identité.
3. Quand tu ouvres le DPI ou un partage réseau, le poste présente ce TGT et reçoit un **ticket de service** propre à cette application.
4. L'application vérifie le ticket : tu entres sans retaper ton mot de passe. **C'est déjà du SSO**, à l'échelle du réseau interne.
Les tickets durent par défaut **10 heures**. C'est pour cela qu'un changement de groupe n'est parfois pris en compte qu'après une déconnexion et une reconnexion.

*d) Groupes et GPO*
On ne donne pas des droits personne par personne, mais à des **groupes** : par exemple `GG_DPI_SagesFemmes` → accès au module obstétrical. C'est le principe **RBAC** (contrôle d'accès basé sur les rôles). Les **GPO** appliquent automatiquement des réglages aux postes et aux utilisateurs : fond d'écran, verrouillage de session au bout de N minutes, lecteurs réseau, imprimantes, politique de mots de passe.

*e) Le SSO web : SAML et OpenID Connect*
Pour les applications web et cloud, Kerberos ne suffit plus. On utilise un **fournisseur d'identité** (IdP : Entra ID, Keycloak, Okta, ou Pro Santé Connect pour la santé) :
1. Tu ouvres l'application ; elle te redirige vers l'IdP.
2. Tu t'authentifies une seule fois auprès de l'IdP (avec mot de passe + 2FA, ou e-CPS).
3. L'IdP renvoie une **assertion SAML** (XML signé) ou un **jeton OIDC** (JSON signé, appelé JWT).
4. L'application fait confiance à la signature et t'ouvre la session.
Les boutons « Se connecter avec Google » que tu vois partout, c'est de l'OpenID Connect.

*f) L'e-SSO hospitalier*
Beaucoup de vieux logiciels médicaux ne savent faire ni Kerberos ni SAML. Les hôpitaux utilisent alors un **e-SSO** (*Enterprise SSO*) : un agent installé sur le poste remplit automatiquement les fenêtres de connexion à ta place, souvent après que tu as inséré ta **carte CPS** ou passé un badge. On y associe souvent le **changement rapide d'utilisateur** sur les postes partagés (« tap and go »).

**4. Exemple concret**

Interroger un annuaire depuis Linux (paquet `ldap-utils`) :
```bash
ldapsearch -H ldaps://dc01.chu-exemple.local \
  -D "bdemaestri@chu-exemple.local" -W \
  -b "OU=Maternite,DC=chu-exemple,DC=local" \
  "(&(objectClass=user)(memberOf=CN=GG_DPI_SagesFemmes,OU=Groupes,DC=chu-exemple,DC=local))" \
  sAMAccountName mail
```
Traduction : « Connecte-toi en LDAPS au contrôleur de domaine dc01, demande-moi mon mot de passe (`-W`), cherche dans l'OU Maternité tous les utilisateurs membres du groupe DPI Sages-femmes, et affiche leur identifiant et leur e-mail. » Le filtre utilise une notation préfixée : `(&(A)(B))` veut dire « A ET B ».

La même chose en Python avec la bibliothèque `ldap3` :
```python
from ldap3 import Server, Connection, ALL

serveur = Server("ldaps://dc01.chu-exemple.local", get_info=ALL)
conn = Connection(serveur, user="bdemaestri@chu-exemple.local",
                  password="********", auto_bind=True)
conn.search("OU=Maternite,DC=chu-exemple,DC=local",
            "(&(objectClass=user)(lockoutTime>=1))",
            attributes=["sAMAccountName", "lockoutTime"])
for entree in conn.entries:
    print(entree.sAMAccountName, entree.lockoutTime)
```
Ce script liste les comptes de la maternité qui ont été **verrouillés**, une tâche typique du support N1/N2.

Commandes utiles sur un poste Windows :
- `whoami /groups` : mes groupes
- `gpresult /r` : les GPO appliquées
- `klist` : mes tickets Kerberos
- `nltest /dsgetdc:chu-exemple.local` : quel contrôleur de domaine me répond

**5. Usages réels**
- **Création, modification et départ** des comptes : à l'arrivée d'une interne, on crée son compte AD et on l'ajoute aux bons groupes ; à son départ, on désactive le compte. Les oublis de désactivation sont une faille classique.
- **Synchronisation** : beaucoup de DPI, de messageries et de logiciels RH lisent l'AD par LDAP pour récupérer les utilisateurs et leurs rôles.
- **Microsoft 365** : Entra Connect synchronise l'AD local vers Entra ID (mode hybride).
- **Gestion des identités (IAM)** : des outils relient le logiciel RH à l'AD pour automatiser ces mouvements de personnel.
