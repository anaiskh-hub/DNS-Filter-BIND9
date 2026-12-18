# Architecture technique – Projet DNS Filter BIND9

## 1. Objectif de l'architecture

Notre objectif est de concevoir une application web sécurisée permettant d'administrer, de configurer et de superviser un serveur DNS BIND9.

Nous souhaitons exploiter les mécanismes existants de BIND9 et du système Linux, sans réécrire le protocole DNS ni développer un nouveau serveur de résolution.

L'architecture repose sur une séparation entre :

- La résolution et le filtrage DNS.
- L'administration des règles de filtrage.
- Le stockage des données.
- La collecte des journaux.
- La consultation des statistiques.
- La sécurisation des accès.

Cette séparation permettra de faciliter le développement, la maintenance, la sécurité et le travail collaboratif.

## 2. Architecture physique et réseau

Notre environnement sera composé de trois machines virtuelles créées avec VirtualBox.

| Paramètre | VM 1 – Serveur | VM 2 – Client A | VM 3 – Client B |
|---|---|---|---|
| Nom | DNS-SERVER | CLIENT-A | CLIENT-B |
| Système | Ubuntu Server 24.04 LTS | Ubuntu Desktop 24.04 LTS | Ubuntu Desktop 24.04 LTS |
| RAM proposée | 4 Go | 4 Go | 4 Go |
| CPU | 2 | 2 | 2 |
| Disque | 25 Go | 25 Go | 25 Go |
| Adresse IP | 192.168.56.10 | 192.168.56.20 | 192.168.56.30 |
| Masque | /24 | /24 | /24 |
| Groupe | Serveur | Adultes | Mineurs |
| DNS | BIND9 local | 192.168.56.10 | 192.168.56.10 |

### Schéma de l'infrastructure

```mermaid
flowchart TD
    INTERNET[Internet]
    NAT[Interface NAT]

    subgraph LAB["Environnement VirtualBox"]
        SERVER["VM 1 - DNS-SERVER<br/>Ubuntu Server<br/>192.168.56.10"]
        NETWORK["Réseau Host-Only<br/>192.168.56.0/24"]
        CLIENTA["VM 2 - CLIENT-A<br/>192.168.56.20<br/>Groupe Adultes"]
        CLIENTB["VM 3 - CLIENT-B<br/>192.168.56.30<br/>Groupe Mineurs"]

        SERVER --- NETWORK
        NETWORK --- CLIENTA
        NETWORK --- CLIENTB
    end

    INTERNET --- NAT
    NAT --- SERVER
```

### Justification de cette architecture

Nous utiliserons un réseau privé Host-Only afin d'isoler notre environnement de test du réseau extérieur.

Le serveur disposera également d'une interface NAT permettant de télécharger les logiciels, d'effectuer les mises à jour et de résoudre les domaines externes.

Les deux machines clientes permettront de vérifier que BIND9 applique des politiques de filtrage différentes en fonction de leurs adresses IP sources.

Une interface NAT temporaire pourra être utilisée sur les clients pour installer leurs logiciels.

## 3. Architecture logicielle générale

L'ensemble des composants principaux sera installé sur la machine virtuelle DNS-SERVER.

```mermaid
flowchart TD
    ADMIN[Navigateur administrateur]
    USER[Navigateur utilisateur]
    PUBLIC[Visiteur anonyme]
    CLIENTS[Clients DNS]
    EXTERNAL[Serveurs DNS externes]

    subgraph SERVER["Serveur Ubuntu"]
        NGINX["Nginx - HTTPS"]
        FLASK["Gunicorn + Flask"]
        DB[(SQLite)]
        MANAGER[DNS Manager]
        CONFIG[Fichiers de configuration RPZ et Views]
        RNDC[RNDC]
        BIND["BIND9 - Daemon named"]
        LOGS[Journaux BIND9]
        COLLECTOR[DNS Collector]

        NGINX --> FLASK
        FLASK <--> DB
        FLASK <--> MANAGER
        MANAGER --> CONFIG
        MANAGER --> RNDC
        CONFIG --> BIND
        RNDC --> BIND
        BIND --> LOGS
        LOGS --> COLLECTOR
        COLLECTOR --> DB
    end

    ADMIN -->|HTTPS| NGINX
    USER -->|HTTPS| NGINX
    PUBLIC -->|HTTPS| NGINX
    CLIENTS <-->|DNS UDP TCP 53| BIND
    BIND <-->|Résolution DNS| EXTERNAL
```

## 4. Responsabilités des composants

| Composant | Responsabilité | Origine |
|---|---|---|
| BIND9 | Résolution, cache et filtrage DNS | Logiciel existant |
| RPZ | Modification des réponses DNS | Mécanisme natif BIND9 |
| Views | Application de configurations différentes | Mécanisme natif BIND9 |
| ACL | Identification et restriction des clients | Mécanisme natif BIND9 |
| RNDC | Administration du daemon named | Outil existant |
| Flask | Gestion des fonctionnalités web | Développement du groupe |
| SQLite | Stockage des données | Logiciel existant |
| DNS Manager | Génération et application des configurations | Développement du groupe |
| DNS Collector | Collecte et traitement des journaux | Développement du groupe |
| Gunicorn | Exécution de l'application Flask | Logiciel existant |
| Nginx | Réception des connexions HTTPS | Logiciel existant |
| OpenSSL | Génération du certificat autosigné | Outil existant |
| systemd | Gestion des services permanents | Mécanisme système existant |

Notre application ne traitera pas directement les paquets DNS.

Le traitement des requêtes restera entièrement assuré par BIND9. Notre contribution concernera principalement l'administration, l'automatisation, la supervision et la sécurisation du système.

## 5. Architecture des communications

Notre solution comportera trois circuits de communication distincts.

### 5.1. Circuit de résolution DNS

Les machines clientes enverront directement leurs requêtes à BIND9.

BIND9 identifiera la politique de filtrage applicable au client.

Si le domaine est autorisé, BIND9 utilisera son cache ou effectuera une résolution externe.

Si le domaine est bloqué, BIND9 produira une réponse de blocage conformément à la politique configurée.

```mermaid
flowchart TD
    A[Requête DNS du client] --> B[Réception par BIND9]
    B --> C[Identification de la View]
    C --> D[Application des politiques RPZ]
    D --> E{Domaine autorisé ?}
    E -->|Oui| F{Réponse disponible en cache ?}
    F -->|Oui| G[Retourner la réponse en cache]
    F -->|Non| H[Résolution DNS externe]
    H --> I[Mettre la réponse en cache]
    I --> J[Retourner la réponse DNS]
    E -->|Non| K[Retourner une réponse de blocage]
```

Ce schéma représente le fonctionnement logique attendu. L'ordre interne exact du traitement RPZ, du cache et de la récursion devra être vérifié avec la configuration BIND9 retenue.

### 5.2. Circuit d'administration

L'administrateur utilisera notre interface web pour définir les règles de filtrage.

Flask enregistrera les modifications dans la base de données et transmettra une demande d'application au DNS Manager.

Le DNS Manager générera les configurations nécessaires, les vérifiera et demandera à BIND9 de les recharger.

```mermaid
sequenceDiagram
    actor Admin as Administrateur
    participant Web as Flask
    participant DB as SQLite
    participant Manager as DNS Manager
    participant Bind as BIND9

    Admin->>Web: Ajouter un domaine à une blacklist
    Web->>Web: Vérifier les droits et les données
    Web->>DB: Enregistrer la règle
    Web->>Manager: Demander l'application
    Manager->>Manager: Générer les fichiers RPZ
    Manager->>Manager: Valider les configurations

    alt Configuration valide
        Manager->>Bind: Appliquer via RNDC
        Bind-->>Manager: Résultat du rechargement
        Manager-->>Web: Retourner le résultat
        Web-->>Admin: Afficher le statut
    else Configuration invalide
        Manager-->>Web: Retourner une erreur
        Web-->>Admin: Configuration non appliquée
    end
```

### 5.3. Circuit de supervision

BIND9 produira des journaux relatifs aux requêtes DNS et aux événements de filtrage.

Le DNS Collector récupérera les informations disponibles et les enregistrera dans SQLite.

L'application web utilisera ensuite ces données pour construire les statistiques et les tableaux de bord.

```mermaid
flowchart LR
    A[BIND9] --> B[Journaux queries et rpz]
    B --> C[DNS Collector]
    C --> D[(SQLite)]
    D --> E[Flask]
    E --> F[Statistiques publiques]
    E --> G[Statistiques individuelles]
    E --> H[Journaux administrateur]
```

Nous devrons expérimenter la corrélation des journaux afin d'identifier précisément les requêtes bloquées et les listes responsables.

## 6. Architecture du filtrage DNS

### 6.1. Mode blacklist

En mode blacklist, les domaines seront autorisés par défaut.

Seuls les domaines appartenant aux blacklists actives seront bloqués, sauf lorsqu'une exception est applicable.

Notre application devra permettre de :

- Créer des blacklists personnalisées.
- Importer des blacklists existantes.
- Ajouter ou supprimer des domaines.
- Combiner plusieurs listes.
- Ajouter des exceptions.

Exemple de règle RPZ :

```dns
example.org    IN A     0.0.0.0
*.example.org  IN A     0.0.0.0
example.org    IN AAAA  ::
*.example.org  IN AAAA  ::
```

Ces règles permettront de produire des réponses de blocage pour les requêtes IPv4 et IPv6 concernées.

### 6.2. Mode whitelist

En mode whitelist, seuls les domaines explicitement autorisés pourront être résolus normalement.

Les autres domaines devront être bloqués.

Nous étudierons la combinaison des règles d'autorisation RPZ, notamment rpz-passthru, avec une politique de blocage par défaut.

Le fonctionnement strict de ce mode devra être validé expérimentalement, notamment pour vérifier l'absence de résolution externe inutile des domaines interdits.

### 6.3. Gestion des exceptions

Les exceptions permettront d'autoriser certains domaines normalement présents dans une blacklist.

Les listes d'origine seront conservées dans la base de données.

Lors de la génération des configurations, les exceptions seront prises en compte selon une politique de priorité définie et testée.

### 6.4. Gestion des groupes

Nous utiliserons les Views et ACL de BIND9 pour appliquer différentes politiques selon l'adresse IP source des clients.

```mermaid
flowchart TD
    CLIENTA["Client A - 192.168.56.20"]
    CLIENTB["Client B - 192.168.56.30"]

    CLIENTA --> ACL[Identification par ACL]
    CLIENTB --> ACL

    ACL --> VIEWA[View Adultes]
    ACL --> VIEWB[View Mineurs]

    VIEWA --> LISTA[Blacklist Publicités]
    VIEWB --> LISTA
    VIEWB --> LISTB[Blacklist Réseaux sociaux]
```

Exemple de comportement attendu :

| Domaine | Groupe Adultes | Groupe Mineurs |
|---|---|---|
| google.com | Autorisé | Autorisé |
| facebook.com | Autorisé | Bloqué |
| tiktok.com | Autorisé | Bloqué |
| Domaine publicitaire de test | Bloqué | Bloqué |

Ces résultats constituent des objectifs de validation et non des résultats déjà obtenus.

## 7. Communication entre Flask et le système Unix

Flask ne devra pas disposer directement des privilèges root.

Nous envisageons un service système dédié, DNS Manager, capable de recevoir des demandes structurées provenant de l'application.

La communication pourra s'effectuer à travers un socket Unix protégé par des permissions.

Le DNS Manager utilisera des commandes prédéfinies :

| Commande | Fonction |
|---|---|
| named-checkconf | Validation de la configuration BIND9 |
| named-checkzone | Validation d'un fichier de zone |
| rndc status | Consultation de l'état du serveur |
| rndc reload | Rechargement des configurations et zones |
| rndc reconfig | Prise en compte des changements de configuration |
| rndc stats | Production des statistiques BIND9 |

Nous utiliserons le module Python subprocess pour exécuter les commandes autorisées et récupérer leurs résultats.

Aucune commande arbitraire saisie depuis l'interface web ne devra être exécutée.

## 8. Gestion des configurations

Nous distinguerons trois états :

- Configuration souhaitée : règles enregistrées dans SQLite.
- Configuration générée : fichiers produits par DNS Manager.
- Configuration active : règles effectivement appliquées par BIND9.

Nous prévoyons le processus suivant :

1. Enregistrer les nouvelles règles.
2. Générer les fichiers temporaires.
3. Vérifier la syntaxe et la cohérence des fichiers.
4. Sauvegarder la dernière configuration valide.
5. Installer les nouveaux fichiers.
6. Recharger BIND9.
7. Vérifier le résultat.
8. Confirmer l'application ou restaurer la configuration précédente.

Si une modification échoue, l'application devra afficher une erreur sans présenter la nouvelle configuration comme active.

BIND9 devra continuer à fonctionner indépendamment de la disponibilité de l'application web.

## 9. Architecture des données

Notre base SQLite contiendra les entités principales suivantes :

| Entité | Informations stockées |
|---|---|
| users | Comptes, mots de passe hachés et rôles |
| groups | Groupes et modes de filtrage |
| clients | Adresses IP et groupes associés |
| filter_lists | Blacklists et whitelists |
| domains | Domaines appartenant aux listes |
| group_lists | Associations entre groupes et listes |
| exceptions | Exceptions aux politiques |
| dns_logs | Événements DNS |
| config_versions | Versions des configurations |
| audit_logs | Actions administratives |

### Modèle relationnel prévisionnel

```mermaid
erDiagram
    GROUPS ||--o{ CLIENTS : contient
    GROUPS ||--o{ GROUP_LISTS : utilise
    FILTER_LISTS ||--o{ GROUP_LISTS : associe
    FILTER_LISTS ||--o{ DOMAINS : contient
    GROUPS ||--o{ EXCEPTIONS : possede
    USERS ||--o{ CLIENTS : associe
    CLIENTS ||--o{ DNS_LOGS : genere
    USERS ||--o{ AUDIT_LOGS : effectue
    CONFIG_VERSIONS ||--o{ DNS_LOGS : contexte
```

Ce modèle sera validé collectivement avant le développement des composants.

Les journaux devront conserver suffisamment d'informations historiques pour rester compréhensibles après une modification des groupes ou des règles.

## 10. Architecture des interfaces et droits d'accès

L'application sera composée de trois espaces.

### Espace public

Accessible sans authentification.

Il permettra uniquement de consulter des statistiques globales ne contenant aucune donnée individuelle.

### Espace utilisateur

Accessible après authentification.

Il permettra à l'utilisateur de consulter ses propres statistiques et les informations individuelles autorisées.

### Espace administrateur

Accessible uniquement aux comptes disposant du rôle administrateur.

Il permettra de gérer les listes, les exceptions, les groupes, les utilisateurs, les configurations et les journaux.

### Matrice des droits

| Fonctionnalité | Public | Utilisateur | Administrateur |
|---|---|---|---|
| Statistiques globales | Oui | Oui | Oui |
| Statistiques individuelles | Non | Ses données | Oui |
| Journaux individuels | Non | À confirmer | Oui |
| Journaux globaux | Non | Non | Oui |
| Gestion des listes | Non | Non | Oui |
| Gestion des groupes | Non | Non | Oui |
| Gestion des utilisateurs | Non | Non | Oui |
| Application des règles DNS | Non | Non | Oui |

Les droits de consultation des journaux individuels devront être confirmés avec le professeur.

Les autorisations seront vérifiées côté serveur sur toutes les routes protégées.

## 11. Architecture de sécurité

La sécurité sera intégrée dès la conception.

```mermaid
flowchart TD
    CLIENT[Navigateur]
    TLS[HTTPS et certificat autosigné]
    AUTH[Authentification]
    RBAC[Contrôle des rôles]
    VALIDATION[Validation des données]
    APP[Application Flask non privilégiée]
    MANAGER[Service système à droits limités]
    CHECK[Validation des configurations]
    DNS[BIND9]

    CLIENT --> TLS
    TLS --> AUTH
    AUTH --> RBAC
    RBAC --> VALIDATION
    VALIDATION --> APP
    APP --> MANAGER
    MANAGER --> CHECK
    CHECK --> DNS
```

Ce circuit représente le traitement d'une opération d'administration. Les statistiques publiques utiliseront une route distincte ne nécessitant pas d'authentification.

### Mesures de protection

| Risque | Protection envisagée |
|---|---|
| Interception des identifiants | HTTPS |
| Accès non autorisé | Authentification |
| Abus de privilèges | Contrôle des rôles |
| Vol de mots de passe | Hachage Argon2id |
| Injection SQL | SQLAlchemy et requêtes paramétrées |
| Attaque CSRF | Jetons CSRF |
| Attaque XSS | Échappement des données |
| Injection de commandes | Commandes prédéfinies et validation |
| Modification des fichiers sensibles | Permissions Unix |
| Compromission de Flask | Séparation des privilèges |
| Configuration DNS invalide | Validation et restauration |
| Divulgation des journaux | Restriction des accès |
| Tentatives de connexion répétées | Limitation des tentatives |

Nous utiliserons un certificat autosigné généré avec OpenSSL.

La clé privée restera sur le serveur et sera protégée par des permissions restrictives.

Le certificat public devra être vérifié et déclaré fiable sur les clients de test.

## 12. Protection des données et RGPD

Les journaux DNS peuvent contenir des informations permettant d'identifier indirectement un utilisateur et de connaître ses habitudes de consultation.

Nous appliquerons les principes suivants :

- Collecter uniquement les informations nécessaires.
- Définir les finalités de la collecte.
- Limiter l'accès aux journaux.
- Informer les utilisateurs.
- Définir une durée de conservation justifiée.
- Supprimer automatiquement les anciennes données.
- Protéger les bases de données et les sauvegardes.
- Ne pas exposer les adresses IP dans les statistiques publiques.
- Documenter les traitements de données.

Les journaux réels et les données personnelles ne seront pas déposés sur GitHub.

La durée de conservation, la base juridique et les responsabilités liées au traitement devront être précisées avant un éventuel déploiement réel.

## 13. Ports et communications système

| Source | Destination | Communication | Utilisation |
|---|---|---|---|
| Clients DNS | BIND9 | 53 UDP/TCP | Requêtes DNS |
| BIND9 | DNS externes | 53 UDP/TCP | Résolution externe |
| Navigateur | Nginx | 443 TCP | Accès HTTPS |
| Nginx | Gunicorn | Socket Unix | Transmission HTTP locale |
| Flask | SQLite | Fichier local | Accès aux données |
| Flask | DNS Manager | Socket Unix envisagé | Demandes d'application |
| DNS Manager | BIND9 | 953 TCP local | Administration RNDC |
| DNS Collector | Journaux | Accès local | Collecte des événements |
| Administrateur système | Serveur | 22 TCP | SSH restreint |

Les ports et interfaces seront vérifiés après installation.

RNDC ne sera pas directement accessible depuis les machines clientes.

## 14. Gestion des services Linux

Les services permanents seront administrés avec systemd.

| Service | Fonction |
|---|---|
| named.service | Résolution et filtrage DNS |
| nginx.service | Accès HTTPS |
| dns-filter-web.service | Application Flask avec Gunicorn |
| dns-manager.service | Application des configurations DNS |
| dns-collector.service | Collecte des journaux |

Les services développés par le groupe disposeront de fichiers systemd adaptés à leurs responsabilités.

Nous définirons leurs comptes d'exécution, permissions, dépendances et conditions de démarrage.

L'objectif sera de permettre le démarrage automatique de la solution après un redémarrage du serveur.

## 15. Répartition de l'architecture entre les membres

| Composant | Responsable principal |
|---|---|
| Infrastructure et réseau | Membre 1 |
| BIND9, RPZ, Views et ACL | Membre 1 |
| DNS Manager et RNDC | Membre 1 |
| Backend Flask | Membre 2 |
| Base de données | Membre 2 |
| Authentification et autorisations | Membre 2 |
| Gestion applicative des règles | Membre 2 |
| Interfaces web | Membre 3 |
| DNS Collector | Membre 3 |
| Statistiques | Membre 3 |
| Nginx, Gunicorn et HTTPS | Membre 3 |
| Sécurité, intégration et tests | Tous |
| Rapport et documentation | Tous |

Les formats de communication entre les composants seront définis collectivement.

Chaque membre devra comprendre les interactions entre son composant et ceux des autres membres.

## 16. Justification des choix techniques

| Choix | Justification |
|---|---|
| Ubuntu Server | Environnement Linux adapté aux services système |
| VirtualBox | Isolation et reproductibilité des expérimentations |
| BIND9 | Serveur DNS existant avec mécanismes natifs de filtrage |
| RPZ | Modification des réponses DNS sans réécrire le protocole |
| Views et ACL | Gestion de plusieurs politiques selon les clients |
| RNDC | Administration native du daemon named |
| Python | Automatisation des opérations système |
| Flask | Framework léger adapté à notre console |
| SQLite | Base de données simple pour notre environnement de test |
| Nginx | Gestion HTTPS et séparation du serveur web |
| Gunicorn | Exécution de Flask dans un environnement de déploiement |
| Socket Unix | Communication locale avec contrôle des permissions |
| systemd | Gestion du cycle de vie des services |
| GitHub | Collaboration, traçabilité et documentation |

Nous privilégions des outils existants, libres et adaptés aux besoins du projet.

## 17. Points techniques restant à valider

Avant de considérer cette architecture comme définitive, nous devrons expérimenter :

- Le fonctionnement des RPZ.
- Les priorités entre les blacklists et les exceptions.
- Le mode whitelist strict.
- Les interactions entre RPZ et DNSSEC.
- Le traitement des requêtes IPv6 et des alias CNAME.
- La configuration des Views et ACL.
- L'identification des listes responsables des blocages dans les journaux.
- Les permissions du DNS Manager.
- La communication entre Flask et les services système.
- La restauration après une erreur de configuration.
- Les accès aux journaux individuels.
- La politique de conservation des données.

## 18. État de l'architecture

L'architecture présentée correspond à notre conception prévisionnelle.

À ce stade, nous avons identifié les composants, défini leurs responsabilités, étudié les communications nécessaires et prévu les principales mesures de sécurité.

Les installations, configurations et tests seront réalisés pendant la phase suivante.

L'architecture pourra évoluer selon les résultats de nos expérimentations, les difficultés rencontrées et les précisions apportées par le professeur.
