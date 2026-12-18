# Guide d'installation – Projet DNS BIND9

## 1. Objectif du document

Ce document décrit les étapes d'installation et de configuration de notre environnement technique.

Notre objectif est de mettre en place un serveur DNS BIND9 opérationnel, puis de développer une application web sécurisée permettant de l'administrer.

Nous utiliserons les mécanismes existants du système Linux et de BIND9, sans réécrire le protocole DNS.

Ce guide sera complété au fur et à mesure de la réalisation du projet avec les configurations définitives et les résultats des tests.

## 2. Prérequis

### 2.1. Outils à installer sur les ordinateurs physiques

| Outil | Utilisation |
|---|---|
| VirtualBox | Création des machines virtuelles |
| Visual Studio Code | Développement de l'application |
| Git | Gestion des versions du code |
| GitHub | Collaboration entre les membres |


### 2.2. Liens de téléchargement

- VirtualBox : https://www.virtualbox.org/wiki/Downloads
- Ubuntu Server : https://ubuntu.com/download/server
- Ubuntu Desktop : https://ubuntu.com/download/desktop
- Visual Studio Code : https://code.visualstudio.com/download
- Git : https://git-scm.com/downloads

Nous utiliserons Ubuntu 24.04 LTS afin de disposer d'un environnement stable et commun aux trois membres.

## 3. Création des machines virtuelles

Nous allons créer trois machines virtuelles avec VirtualBox.

| Paramètre | VM 1 | VM 2 | VM 3 |
|---|---|---|---|
| Nom | DNS-SERVER | CLIENT-A | CLIENT-B |
| Système | Ubuntu Server 24.04 LTS | Ubuntu Desktop 24.04 LTS | Ubuntu Desktop 24.04 LTS |
| RAM proposée | 4 Go | 4 Go | 4 Go |
| CPU | 2 | 2 | 2 |
| Disque | 25 Go | 25 Go | 25 Go |
| Adresse IP | 192.168.56.10 | 192.168.56.20 | 192.168.56.30 |
| Masque | /24 | /24 | /24 |
| Rôle | Serveur DNS et web | Client adulte | Client mineur |

Les ressources pourront être adaptées aux capacités des ordinateurs disponibles.

### 3.1. Rôle de la VM serveur

Cette machine hébergera :

- BIND9.
- L'application Flask.
- La base de données SQLite.
- Nginx et Gunicorn.
- Le service DNS Manager.
- Le service DNS Collector.

### 3.2. Rôle des machines clientes

Les deux machines clientes permettront de vérifier :

- La résolution DNS.
- Le filtrage des domaines.
- L'application de politiques différentes selon les groupes.
- L'accès à l'application web.
- Les restrictions d'accès aux informations individuelles.

## 4. Configuration réseau VirtualBox

### 4.1. Création du réseau privé

Dans VirtualBox, créer un réseau Host-Only avec les paramètres suivants :

- Adresse de l'interface hôte : 192.168.56.1.
- Masque : 255.255.255.0.
- Serveur DHCP : désactivé.

Nous utiliserons des adresses IP fixes afin de faciliter l'identification des clients par BIND9.

### 4.2. Configuration des cartes réseau

| Machine | Adaptateur 1 | Adaptateur 2 |
|---|---|---|
| DNS-SERVER | NAT | Host-Only |
| CLIENT-A | Host-Only | NAT temporaire si nécessaire |
| CLIENT-B | Host-Only | NAT temporaire si nécessaire |

Le NAT permettra notamment de télécharger les logiciels et les mises à jour.

Le réseau Host-Only permettra aux machines de communiquer entre elles dans un environnement privé.

Les clients pourront utiliser temporairement une interface NAT pendant l'installation de leurs logiciels. Pendant les tests DNS, nous vérifierons qu'ils interrogent bien notre serveur BIND9.

Sans interface NAT ou passerelle Internet, les clients pourront tester les réponses DNS et accéder à notre application locale, mais ne pourront pas nécessairement naviguer sur Internet.

## 5. Configuration réseau du serveur Ubuntu

### 5.1. Identifier les interfaces

    ip a
    ip route

Ces commandes permettent d'identifier les interfaces réseau et les routes utilisées par le système.

Nous devons repérer l'interface NAT et l'interface Host-Only avant de modifier la configuration.

### 5.2. Configuration Netplan

Afficher les fichiers de configuration :

    ls /etc/netplan/

Sauvegarder la configuration existante avant de la modifier.

Exemple de configuration prévisionnelle :

    network:
      version: 2
      ethernets:
        enp0s3:
          dhcp4: true
        enp0s8:
          dhcp4: false
          addresses:
            - 192.168.56.10/24

Explications :

| Paramètre | Signification |
|---|---|
| enp0s3 | Exemple de nom de l'interface NAT |
| dhcp4: true | Obtention automatique de la configuration réseau |
| enp0s8 | Exemple de nom de l'interface privée |
| dhcp4: false | Désactivation de l'attribution automatique |
| addresses | Adresse IP fixe du serveur |
| /24 | Masque réseau 255.255.255.0 |

Les noms des interfaces devront être adaptés aux résultats de la commande ip a.

Vérifier et appliquer la configuration depuis la console de la VM :

    sudo netplan generate
    sudo netplan try

### 5.3. Configuration des clients

Dans les paramètres réseau d'Ubuntu Desktop, configurer manuellement les adresses IPv4 des interfaces privées.

CLIENT-A :

- Adresse IP : 192.168.56.20
- Masque : 255.255.255.0
- DNS : 192.168.56.10

CLIENT-B :

- Adresse IP : 192.168.56.30
- Masque : 255.255.255.0
- DNS : 192.168.56.10

Aucune passerelle par défaut ne sera définie sur l'interface Host-Only.

La configuration DNS des clients sera activée après la mise en service de BIND9.

### 5.4. Tests de communication

Depuis le serveur :

    ping -c 4 192.168.56.20
    ping -c 4 192.168.56.30

Depuis les clients :

    ping -c 4 192.168.56.10

Depuis le serveur, vérifier également l'accès à Internet :

    ping -c 4 1.1.1.1
    getent hosts example.org

Un échec de ping ne signifie pas nécessairement que le réseau est indisponible : certains équipements bloquent les requêtes ICMP.

## 6. Installation des outils système

Toutes les commandes de cette section seront exécutées sur DNS-SERVER.

### 6.1. Mise à jour du système

    sudo apt update
    sudo apt upgrade -y

La commande apt update actualise la liste des paquets disponibles.

La commande apt upgrade installe les mises à jour disponibles.

### 6.2. Installation des outils DNS

    sudo apt install -y bind9 bind9-utils dnsutils

| Paquet | Utilisation |
|---|---|
| bind9 | Installation du serveur DNS |
| bind9-utils | Outils d'administration et de validation |
| dnsutils | Outils de test, notamment dig |

### 6.3. Installation des outils de développement

    sudo apt install -y python3 python3-pip python3-venv
    sudo apt install -y sqlite3 git

### 6.4. Installation des outils web et de sécurité

    sudo apt install -y nginx openssl
    sudo apt install -y openssh-server ufw
    sudo apt install -y logrotate tcpdump

| Outil | Utilisation |
|---|---|
| Nginx | Serveur web et reverse proxy |
| OpenSSL | Gestion des certificats et des clés |
| OpenSSH | Administration distante |
| UFW | Pare-feu |
| Logrotate | Rotation des fichiers journaux |
| Tcpdump | Analyse des communications réseau |

Nginx sera configuré avant d'être rendu accessible aux clients.

### 6.5. Vérification des installations

    named -v
    python3 --version
    sqlite3 --version
    nginx -v
    openssl version
    git --version

Les versions réellement installées seront conservées dans la documentation technique.

## 7. Mise en service de BIND9

### 7.1. Gestion du daemon

BIND9 repose sur un daemon appelé named.

Un daemon est un processus fonctionnant en arrière-plan et fournissant un service indépendamment d'un terminal utilisateur.

Commandes de gestion :

    sudo systemctl enable --now named
    sudo systemctl status named

Autres commandes utiles :

    sudo systemctl start named
    sudo systemctl stop named
    sudo systemctl restart named

Selon le paquet installé, le service peut également être accessible sous le nom bind9.service.

### 7.2. Fichiers de configuration

Les principaux fichiers se trouvent dans /etc/bind/.

| Fichier | Rôle |
|---|---|
| named.conf | Configuration principale |
| named.conf.options | Paramètres généraux |
| named.conf.local | Déclaration des zones locales |
| named.conf.default-zones | Zones fournies par défaut |
| rndc.key | Clé d'administration RNDC |

Nous sauvegarderons les fichiers avant chaque modification importante.

### 7.3. Configuration initiale du DNS

Modifier le fichier :

    sudo nano /etc/bind/named.conf.options

Exemple de configuration initiale :

    options {
        directory "/var/cache/bind";

        recursion yes;

        listen-on port 53 {
            127.0.0.1;
            192.168.56.10;
        };

        listen-on-v6 { none; };

        allow-query {
            localhost;
            192.168.56.0/24;
        };

        allow-recursion {
            localhost;
            192.168.56.0/24;
        };

        allow-query-cache {
            localhost;
            192.168.56.0/24;
        };

        forwarders {
            1.1.1.1;
            9.9.9.9;
        };

        forward only;

        dnssec-validation auto;
    };

Les forwarders pourront être adaptés aux contraintes du réseau universitaire.

### 7.4. Explication des paramètres

| Paramètre | Signification |
|---|---|
| directory | Répertoire de travail de BIND9 |
| recursion yes | Autoriser les résolutions récursives |
| listen-on | Définir les adresses d'écoute du DNS |
| allow-query | Restreindre les clients autorisés |
| allow-recursion | Restreindre la résolution récursive |
| allow-query-cache | Restreindre l'accès au cache |
| forwarders | Serveurs DNS externes |
| forward only | Utiliser les forwarders lorsque nécessaire |
| dnssec-validation | Activer la validation DNSSEC |

Le cache est directement intégré à BIND9. Il ne sera pas nécessaire de développer notre propre système de cache.

La configuration initiale limite le transport DNS à IPv4. Cela n'empêche pas les clients de demander des enregistrements AAAA.

### 7.5. Validation et rechargement

    sudo named-checkconf
    sudo rndc reload
    sudo systemctl status named

La commande named-checkconf vérifie la configuration.

La commande rndc reload demande au daemon named de recharger ses configurations.

### 7.6. Premier test DNS

Depuis le serveur :

    dig @127.0.0.1 example.org A

Depuis les clients :

    dig @192.168.56.10 example.org A

Résultat attendu : une réponse contenant une adresse IPv4 valide.

Tester également TCP :

    dig @192.168.56.10 example.org A +tcp

### 7.7. Vérification du cache

Effectuer plusieurs fois la même requête et observer le temps de réponse et le TTL.

    dig @192.168.56.10 example.org A
    dig @192.168.56.10 example.org A

Une diminution du temps de réponse ou du TTL peut constituer un indice de l'utilisation du cache. Les compteurs et les observations réseau permettront de compléter cette vérification.

## 8. Configuration d'une première blacklist

### 8.1. Principe des RPZ

RPZ signifie Response Policy Zone.

Ce mécanisme permet à BIND9 de modifier certaines réponses DNS selon les règles définies par l'administrateur.

Nous allons utiliser ce mécanisme natif afin de ne pas développer notre propre serveur DNS.

### 8.2. Création du répertoire des zones

    sudo mkdir -p /etc/bind/rpz

### 8.3. Création d'une première zone RPZ

Créer le fichier :

    sudo nano /etc/bind/rpz/blacklist.db

Contenu prévisionnel :

    $TTL 60

    @ IN SOA localhost. root.localhost. (
        2026121801
        1H
        15M
        1W
        60
    )

    @ IN NS localhost.

    example.org   IN A     0.0.0.0
    example.org   IN AAAA  ::
    *.example.org IN A     0.0.0.0
    *.example.org IN AAAA  ::

Les règles permettent de modifier les réponses IPv4 et IPv6 concernant le domaine et ses sous-domaines.

Dans une zone RPZ, les noms déclencheurs sont relatifs à la zone. Il ne faut donc pas ajouter automatiquement un point final aux noms de domaine placés dans la partie gauche de ces enregistrements.

### 8.4. Déclaration de la zone

Dans /etc/bind/named.conf.local, ajouter :

    zone "blacklist.rpz" {
        type master;
        file "/etc/bind/rpz/blacklist.db";
        allow-query { none; };
        allow-transfer { none; };
    };

Dans le bloc options de named.conf.options, ajouter :

    response-policy {
        zone "blacklist.rpz";
    };

### 8.5. Validation de la configuration

    sudo named-checkzone blacklist.rpz /etc/bind/rpz/blacklist.db
    sudo named-checkconf -z
    sudo rndc reload

En cas d'erreur, ne pas appliquer la configuration avant de l'avoir corrigée.

### 8.6. Test du filtrage

Depuis un client :

    dig @192.168.56.10 example.org A +short
    dig @192.168.56.10 example.org AAAA +short

Résultats attendus :

- IPv4 : 0.0.0.0
- IPv6 : ::

Tester ensuite un domaine absent de la blacklist :

    dig @192.168.56.10 example.net A

Le domaine non blacklisté doit continuer à être résolu normalement.

Ces résultats devront être confirmés expérimentalement, notamment en tenant compte de DNSSEC et de la version de BIND9 utilisée.

## 9. Configuration avancée du filtrage

Après validation de la première blacklist, nous réaliserons les configurations suivantes.

| Fonctionnalité | Mécanisme envisagé |
|---|---|
| Plusieurs blacklists | Zones RPZ ou fusion des listes dans une zone générée |
| Exceptions | rpz-passthru et priorité des politiques |
| Whitelist | Autorisations explicites et blocage par défaut |
| Groupes | Views |
| Identification des clients | ACL et adresses IP sources |
| Actualisation des règles | RNDC |

Pour le mode whitelist, nous étudierons notamment le paramètre qname-wait-recurse afin d'éviter les résolutions externes inutiles des domaines interdits.

Nous vérifierons également les interactions entre RPZ, DNSSEC, les alias CNAME et les différents types de requêtes.

Lorsque les Views seront activées, les déclarations de zones existantes devront être réorganisées en conséquence. Nous ne les ajouterons pas simplement à la configuration initiale sans validation.

Les configurations définitives seront ajoutées à cette section après expérimentation.

## 10. Administration de BIND9 avec RNDC

RNDC signifie Remote Name Daemon Control.

Cet outil permet de communiquer avec le daemon named.

Commandes principales :

    sudo rndc status
    sudo rndc reload
    sudo rndc reconfig
    sudo rndc stats

| Commande | Utilisation |
|---|---|
| status | Vérifier l'état du serveur |
| reload | Recharger les configurations et zones |
| reconfig | Recharger la configuration et prendre en compte les nouvelles zones |
| stats | Produire les statistiques du serveur |

RNDC utilise généralement le port TCP 953 et un mécanisme d'authentification par clé partagée.

L'accès sera limité au serveur local.

Nous vérifierons les ports utilisés :

    sudo ss -tulnp

La clé RNDC ne devra jamais être déposée sur GitHub.

Notre application Flask ne communiquera pas directement avec les clients DNS. Elle utilisera un service système disposant de permissions limitées pour appliquer les configurations via RNDC.

## 11. Installation de l'environnement Python

### 11.1. Récupération du dépôt GitHub

    git clone URL_DU_DEPOT_GITHUB
    cd DNS-Filter-BIND9

L'adresse URL_DU_DEPOT_GITHUB sera remplacée par l'adresse réelle du dépôt privé.

Chaque membre utilisera ses propres identifiants GitHub.

### 11.2. Création de l'environnement virtuel Python

    python3 -m venv .venv
    source .venv/bin/activate

Un environnement virtuel permet d'isoler les dépendances Python de notre application des bibliothèques installées au niveau du système.

### 11.3. Installation des bibliothèques

    pip install flask
    pip install flask-sqlalchemy
    pip install flask-login
    pip install flask-wtf
    pip install flask-migrate
    pip install flask-limiter
    pip install argon2-cffi
    pip install gunicorn
    pip install pytest

### 11.4. Rôle des bibliothèques

| Bibliothèque | Utilisation |
|---|---|
| Flask | Framework web |
| Flask-SQLAlchemy | Gestion de la base de données |
| Flask-Login | Authentification et sessions |
| Flask-WTF | Formulaires et protection CSRF |
| Flask-Migrate | Évolution de la base de données |
| Flask-Limiter | Limitation des tentatives de connexion |
| Argon2-cffi | Hachage des mots de passe |
| Gunicorn | Serveur applicatif |
| Pytest | Tests automatisés |

### 11.5. Gestion des dépendances

Après validation des dépendances dans un environnement de développement propre :

    pip freeze > requirements.txt

Les autres membres pourront installer les mêmes versions avec :

    pip install -r requirements.txt

Le fichier requirements.txt sera versionné sur GitHub.

Le dossier .venv ne sera pas partagé.

## 12. Installation et préparation de SQLite

SQLite sera utilisé pour stocker :

- Les utilisateurs et les rôles.
- Les groupes et les clients.
- Les blacklists et whitelists.
- Les domaines et les exceptions.
- Les journaux DNS.
- Les versions de configuration.
- Les journaux d'audit.

Vérifier l'installation :

    sqlite3 --version

La base de données sera créée à partir des modèles SQLAlchemy développés par le membre chargé du backend.

La base contenant les données réelles ne sera pas déposée sur GitHub.

Seuls le modèle de données, les migrations et les données de test fictives seront versionnés.

## 13. Communication entre Flask et BIND9

Nous développerons un composant appelé DNS Manager.

Son rôle sera de :

1. Recevoir une demande d'application des règles.
2. Vérifier les paramètres transmis.
3. Générer les fichiers de configuration RPZ.
4. Valider les fichiers.
5. Appliquer la configuration avec RNDC.
6. Retourner le résultat à Flask.
7. Restaurer la dernière configuration valide en cas d'échec.

La communication entre Flask et DNS Manager pourra utiliser un socket Unix protégé par des permissions système.

Nous utiliserons le module Python subprocess pour lancer les outils système nécessaires.

Les commandes exécutables seront prédéfinies. Nous n'autoriserons pas l'exécution de commandes arbitraires saisies depuis l'interface web.

Flask ne sera jamais exécuté en root.

Les permissions, la validation des paramètres et le mécanisme de restauration seront testés avant d'activer l'administration automatique.

## 14. Configuration des journaux DNS

BIND9 possède un mécanisme natif de journalisation.

Nous étudierons principalement les catégories :

- queries : requêtes DNS reçues.
- rpz : événements liés aux politiques de filtrage.

Créer un répertoire dédié :

    sudo mkdir -p /var/log/named
    sudo chown bind:bind /var/log/named
    sudo chmod 750 /var/log/named

L'utilisation de ce chemin devra être vérifiée avec le profil AppArmor installé sur Ubuntu. Nous utiliserons un emplacement autorisé par le système sans désactiver AppArmor.

Exemple de configuration logging à intégrer dans un fichier de configuration approprié :

    logging {
        channel dns_queries {
            file "/var/log/named/queries.log"
                versions 3 size 10m;
            severity info;
            print-time yes;
            print-category yes;
        };

        channel dns_rpz {
            file "/var/log/named/rpz.log"
                versions 3 size 10m;
            severity info;
            print-time yes;
            print-category yes;
        };

        category queries { dns_queries; };
        category rpz { dns_rpz; };
    };

Cette configuration devra être fusionnée avec les éventuels paramètres logging existants.

Valider puis recharger :

    sudo named-checkconf
    sudo rndc reload
    sudo rndc querylog on

Consulter les journaux :

    sudo tail -f /var/log/named/queries.log

    sudo tail -f /var/log/named/rpz.log

Consulter les erreurs du service :

    sudo journalctl -u named -n 50

Le composant DNS Collector récupérera les informations disponibles et les enregistrera dans SQLite.

Nous vérifierons la possibilité d'associer les requêtes aux listes responsables des blocages.

L'absence d'une ligne RPZ ne sera pas considérée automatiquement comme une preuve de résolution réussie.

La rotation des fichiers et la suppression périodique des données seront configurées conformément à la politique de conservation retenue.

## 15. Configuration du certificat autosigné

Nous utiliserons OpenSSL pour créer un certificat HTTPS destiné à notre environnement de test.

Créer le répertoire :

    sudo mkdir -p /etc/ssl/dns-filter

Générer le certificat et sa clé privée :

    sudo openssl req -x509 -nodes -days 365 \
      -newkey rsa:3072 \
      -keyout /etc/ssl/dns-filter/server.key \
      -out /etc/ssl/dns-filter/server.crt \
      -subj "/CN=192.168.56.10" \
      -addext "subjectAltName=IP:192.168.56.10"

Protéger la clé privée :

    sudo chown root:root /etc/ssl/dns-filter/server.key
    sudo chmod 600 /etc/ssl/dns-filter/server.key

| Fichier | Rôle |
|---|---|
| server.crt | Certificat public du serveur |
| server.key | Clé privée du serveur |

Le certificat public pourra être transmis aux clients par un moyen sécurisé.

Les clients devront vérifier son authenticité et le déclarer comme fiable pour éviter les avertissements du navigateur.

La clé privée restera exclusivement sur le serveur et ne sera jamais déposée sur GitHub.

## 16. Configuration de Nginx et Gunicorn

### 16.1. Principe

Nginx recevra les connexions HTTPS sur le port 443.

Gunicorn exécutera l'application Flask.

Nginx transmettra les requêtes à Gunicorn par un socket Unix local.

Le chemin du socket prévu est :

    /run/dns-filter/gunicorn.sock

### 16.2. Configuration Nginx

Créer un fichier de configuration :

    sudo nano /etc/nginx/sites-available/dns-filter

Exemple prévisionnel :

    server {
        listen 192.168.56.10:443 ssl;
        server_name 192.168.56.10;

        ssl_certificate /etc/ssl/dns-filter/server.crt;
        ssl_certificate_key /etc/ssl/dns-filter/server.key;

        ssl_protocols TLSv1.2 TLSv1.3;

        location / {
            proxy_pass http://unix:/run/dns-filter/gunicorn.sock;

            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

Cette configuration sera activée après le développement de l'application Flask et la création du service Gunicorn.

Activer la configuration :

    sudo ln -s /etc/nginx/sites-available/dns-filter \
      /etc/nginx/sites-enabled/dns-filter

Désactiver le site par défaut s'il n'est pas nécessaire :

    sudo rm -f /etc/nginx/sites-enabled/default

Valider la configuration :

    sudo nginx -t
    sudo systemctl reload nginx

L'adresse d'accès prévue sera :

    https://192.168.56.10

### 16.3. Déploiement de Gunicorn

Gunicorn sera exécuté avec un compte système non privilégié.

Il sera configuré pour écouter sur le socket Unix prévu.

Les permissions du socket permettront uniquement aux processus autorisés, notamment Nginx, de communiquer avec l'application.

Le fichier systemd définitif sera créé après validation de la structure du backend et de son point d'entrée.

## 17. Gestion des services avec systemd

Nous utiliserons systemd pour gérer les services permanents.

| Service | Origine | Rôle |
|---|---|---|
| named.service | BIND9 | DNS et filtrage |
| nginx.service | Nginx | HTTPS |
| dns-filter-web.service | À développer | Application Gunicorn et Flask |
| dns-manager.service | À développer | Application des règles DNS |
| dns-collector.service | À développer | Collecte des journaux |

Les fichiers de nos services seront installés dans :

    /etc/systemd/system/

Commandes utiles :

    sudo systemctl daemon-reload
    sudo systemctl enable NOM_SERVICE
    sudo systemctl start NOM_SERVICE
    sudo systemctl status NOM_SERVICE
    sudo journalctl -u NOM_SERVICE

NOM_SERVICE sera remplacé par le nom réel du service concerné.

L'objectif est de permettre le démarrage automatique de notre solution et de surveiller l'état de ses composants.

## 18. Configuration du pare-feu

Nous utiliserons UFW pour limiter les communications réseau.

Ports prévus :

| Port | Protocole | Service |
|---|---|---|
| 53 | UDP et TCP | DNS |
| 443 | TCP | HTTPS |
| 
