# Plan de réalisation – Projet de filtrage DNS

## 1. Objectif du projet

Notre objectif est de développer une console web sécurisée permettant d'administrer, de configurer et de superviser un serveur DNS BIND9.

Nous allons nous appuyer sur les mécanismes existants de BIND9 et du système Linux, sans réécrire le protocole DNS.

Le projet sera réalisé par trois membres sur une durée de 14 jours.

Nous commencerons par une version simple et fonctionnelle, puis nous intégrerons progressivement l'ensemble des fonctionnalités demandées. Les améliorations facultatives seront réalisées uniquement si le temps restant le permet.

## 2. Architecture technique

Notre infrastructure sera composée de trois machines virtuelles.

| Paramètre | VM 1 – Serveur | VM 2 – Client A | VM 3 – Client B |
|---|---|---|---|
| Système | Ubuntu Server 24.04 LTS | Ubuntu Desktop | Ubuntu Desktop |
| RAM proposée | 4 Go | 4 Go | 4 Go |
| CPU | 2 | 2 | 2 |
| Disque | 25 Go | 25 Go | 25 Go |
| Adresse IP | 192.168.56.10 | 192.168.56.20 | 192.168.56.30 |
| Groupe | Serveur | Adultes | Mineurs |
| Réseau | NAT + réseau privé hôte | Réseau privé hôte | Réseau privé hôte |

Les deux clients utiliseront le serveur 192.168.56.10 comme serveur DNS.

La VM serveur hébergera l'ensemble des services DNS, web et de stockage.

Les machines clientes permettront de vérifier le fonctionnement des différents profils de filtrage et les restrictions d'accès à l'application.

## 3. Outils et logiciels à installer

### 3.1. Sur la machine virtuelle serveur

| Outil | Utilisation |
|---|---|
| Ubuntu Server | Système d'exploitation Linux |
| BIND9 | Résolution DNS, cache et filtrage |
| BIND9-utils | Administration et validation des configurations |
| DNSutils | Tests des requêtes DNS |
| Python 3 | Développement et automatisation |
| Flask | Application web |
| SQLite | Stockage des données |
| SQLAlchemy | Manipulation de la base de données |
| Flask-Login | Authentification |
| Flask-WTF | Protection des formulaires |
| Argon2 | Hachage des mots de passe |
| Nginx | Serveur web et HTTPS |
| Gunicorn | Exécution de l'application Flask |
| OpenSSL | Génération du certificat autosigné |
| OpenSSH | Administration distante |
| UFW | Pare-feu |
| Logrotate | Rotation des journaux |
| Git | Gestion des versions |
| Pytest | Tests automatisés |

### 3.2. Sur les machines clientes

- Navigateur web.
- DNSutils pour effectuer les requêtes DNS.
- Wireshark pour analyser les échanges réseau.

### 3.3. Outils collaboratifs

- GitHub : partage du code et de la documentation.
- GitHub Issues : répartition des tâches.
- GitHub Projects : suivi de l'avancement.
- Visual Studio Code : développement.
- Draw.io : réalisation des schémas.
- Bootstrap : interfaces web.
- Chart.js : graphiques statistiques.

## 4. Paramètres système

| Service | Port ou moyen de communication |
|---|---|
| BIND9 / named | 53 UDP et TCP |
| Nginx / HTTPS | 443 TCP |
| SSH | 22 TCP, accès restreint |
| RNDC | 953 TCP, accès local uniquement |
| Gunicorn | Socket Unix |
| SQLite | Fichier local |
| DNS Manager | Communication locale sécurisée |
| DNS Collector | Lecture locale des journaux |

Les services permanents seront administrés avec systemd.

Les comptes système et les permissions seront séparés afin de limiter les privilèges de chaque composant.

## 5. Étapes de réalisation

### Phase 1 – Préparation de l'infrastructure

- [ ] Créer les trois machines virtuelles.
- [ ] Installer les systèmes Linux.
- [ ] Configurer les interfaces réseau.
- [ ] Attribuer les adresses IP fixes.
- [ ] Vérifier la communication entre les machines.
- [ ] Configurer l'accès SSH.
- [ ] Installer les outils nécessaires.

**Objectif :** disposer d'un environnement de développement et de test opérationnel.

**Validation :** les clients peuvent communiquer avec le serveur et le serveur dispose d'un accès Internet.

### Phase 2 – Installation et configuration de BIND9

- [ ] Installer BIND9.
- [ ] Identifier les fichiers de configuration.
- [ ] Comprendre le fonctionnement du daemon named.
- [ ] Configurer la résolution récursive.
- [ ] Configurer le cache DNS.
- [ ] Restreindre les requêtes au réseau autorisé.
- [ ] Configurer et tester RNDC.
- [ ] Effectuer les premiers tests avec dig.

**Objectif :** disposer d'un serveur DNS opérationnel avant d'ajouter le filtrage.

**Validation :** les deux clients obtiennent une réponse DNS normale pour un domaine existant.

### Phase 3 – Mise en place du filtrage DNS

- [ ] Comprendre les Response Policy Zones (RPZ).
- [ ] Créer une première blacklist.
- [ ] Configurer une réponse IPv4 de blocage 0.0.0.0.
- [ ] Traiter les requêtes IPv6 et les autres types de requêtes.
- [ ] Tester le filtrage des sous-domaines.
- [ ] Combiner plusieurs blacklists.
- [ ] Mettre en place les exceptions.
- [ ] Configurer un mode whitelist avec blocage par défaut.
- [ ] Tester les priorités entre les règles.
- [ ] Configurer les ACL et les Views.
- [ ] Associer les clients à leurs groupes respectifs.

**Objectif :** maîtriser manuellement les mécanismes de filtrage de BIND9.

**Validation :** deux clients peuvent recevoir des réponses différentes pour un même domaine selon leur groupe.

Le mode whitelist devra être testé afin de vérifier que les domaines non autorisés ne sont pas résolus inutilement auprès de serveurs externes.

### Phase 4 – Intégration entre l'application et BIND9

- [ ] Développer un générateur de fichiers de configuration RPZ.
- [ ] Générer les configurations des groupes.
- [ ] Valider les fichiers avec named-checkconf et named-checkzone.
- [ ] Appliquer les configurations avec RNDC.
- [ ] Récupérer les résultats des commandes système.
- [ ] Gérer les erreurs d'application.
- [ ] Conserver la dernière configuration valide.
- [ ] Restreindre les permissions du service d'administration.

**Objectif :** permettre à notre application de transmettre des ordres au serveur DNS sans développer un nouveau serveur DNS.

L'application Flask ne devra pas être exécutée avec les privilèges root.

### Phase 5 – Base de données et backend

- [ ] Concevoir le modèle relationnel.
- [ ] Créer la base SQLite.
- [ ] Développer les modèles SQLAlchemy.
- [ ] Développer la gestion des comptes.
- [ ] Développer la gestion des groupes.
- [ ] Développer la gestion des blacklists et whitelists.
- [ ] Développer l'importation des listes externes.
- [ ] Développer la gestion des exceptions.
- [ ] Intégrer le mécanisme de génération des configurations.
- [ ] Gérer les droits d'accès.

### Phase 6 – Développement des interfaces web

- [ ] Créer une page de connexion.
- [ ] Créer un tableau de bord administrateur.
- [ ] Créer une page de gestion des listes.
- [ ] Créer une page de gestion des exceptions.
- [ ] Créer une page de gestion des groupes.
- [ ] Créer une page de gestion des utilisateurs.
- [ ] Créer une page de consultation des journaux.
- [ ] Créer une page de statistiques globales.
- [ ] Créer un espace individuel authentifié.
- [ ] Afficher l'état des configurations DNS appliquées.

**Objectif :** permettre l'administration de BIND9 depuis le navigateur.

### Phase 7 – Journaux et statistiques

- [ ] Configurer la journalisation native de BIND9.
- [ ] Étudier les catégories de logs queries et rpz.
- [ ] Développer un collecteur de journaux.
- [ ] Identifier les adresses IP sources.
- [ ] Identifier les domaines demandés.
- [ ] Identifier les requêtes bloquées.
- [ ] Identifier les blacklists responsables des blocages.
- [ ] Stocker les événements dans SQLite.
- [ ] Calculer les statistiques globales et individuelles.
- [ ] Mettre en place une politique de conservation des données.

Les statistiques publiques ne devront contenir aucune information permettant d'identifier un utilisateur.

### Phase 8 – Sécurité et déploiement

- [ ] Configurer Nginx et Gunicorn.
- [ ] Générer un certificat autosigné avec OpenSSL.
- [ ] Configurer HTTPS.
- [ ] Protéger la clé privée du certificat.
- [ ] Protéger la clé RNDC.
- [ ] Sécuriser les mots de passe.
- [ ] Vérifier les droits sur toutes les routes web.
- [ ] Protéger les formulaires contre les attaques CSRF.
- [ ] Prévenir les injections SQL.
- [ ] Prévenir les injections de commandes système.
- [ ] Protéger les sessions utilisateurs.
- [ ] Configurer le pare-feu.
- [ ] Configurer les permissions Unix.
- [ ] Configurer les services systemd.
- [ ] Documenter les mesures liées au RGPD.

La sécurité sera prise en compte dès le début du développement, et non uniquement à la fin.

### Phase 9 – Tests et documentation

- [ ] Tester la résolution DNS.
- [ ] Tester les blacklists.
- [ ] Tester les whitelists.
- [ ] Tester les exceptions.
- [ ] Tester les groupes.
- [ ] Tester l'importation des listes.
- [ ] Tester les journaux et statistiques.
- [ ] Tester les restrictions d'accès.
- [ ] Tester l'application des configurations.
- [ ] Tester la restauration après une erreur.
- [ ] Tester le démarrage automatique des services.
- [ ] Rédiger le guide de déploiement.
- [ ] Rédiger le rapport final.
- [ ] Préparer la présentation orale.

## 6. Répartition des responsabilités

### Membre 1 – Infrastructure, DNS et intégration système

- Installation des machines virtuelles.
- Configuration réseau.
- Installation et configuration de BIND9.
- Résolution DNS et cache.
- RPZ, blacklists et whitelists.
- Exceptions, Views et ACL.
- Génération des configurations.
- Communication avec RNDC.
- Tests DNS.
- Documentation système.

### Membre 2 – Backend, base de données et administration

- Conception de la base de données.
- Développement Flask.
- Gestion des comptes et des rôles.
- Authentification et autorisations.
- Gestion des listes et importations.
- Gestion des exceptions.
- Gestion des groupes.
- Intégration avec le service d'administration DNS.
- Tests du backend.

### Membre 3 – Interfaces, supervision et déploiement sécurisé

- Développement des interfaces web.
- Tableau de bord administrateur.
- Pages publiques et individuelles.
- Collecte et exploitation des journaux.
- Calcul et affichage des statistiques.
- Configuration Nginx et Gunicorn.
- HTTPS et certificat autosigné.
- Protection des données.
- Tests des interfaces.

### Responsabilités communes

Les trois membres participeront à :

- La compréhension du fonctionnement de BIND9.
- La définition de l'architecture.
- La conception du modèle de données.
- La sécurisation de leurs composants respectifs.
- L'intégration des différentes parties.
- La revue du code.
- La réalisation des tests.
- La rédaction du rapport.
- La préparation de la soutenance.

Chaque membre devra être capable d'expliquer le fonctionnement global du projet, et pas uniquement sa partie.

## 7. Planning prévisionnel sur 14 jours

| Période | Membre 1 | Membre 2 | Membre 3 |
|---|---|---|---|
| J1–J2 | Infrastructure, réseau et BIND9 | Modèle de données et initialisation Flask | Maquettes et préparation du déploiement web |
| J3–J4 | RPZ, blacklists, exceptions | Gestion des listes, comptes et droits | Interfaces principales et étude des journaux |
| J5–J6 | Whitelist, Views et ACL | Gestion des groupes et intégration DNS | Collecteur et statistiques |
| J7 | Automatisation DNS | Intégration du backend | Intégration des interfaces |
| J8–J10 | Intégration et tests collectifs | Intégration et tests collectifs | Intégration et tests collectifs |
| J11–J12 | Corrections et sécurisation | Corrections et sécurisation | HTTPS, déploiement et corrections |
| J13–J14 | Rapport et soutenance | Rapport et soutenance | Rapport et soutenance |

L'objectif est d'obtenir une première version intégrée à la fin de la première semaine.

La deuxième semaine sera principalement consacrée aux fonctionnalités restantes, aux tests, à la sécurité et à la documentation.

## 8. Priorisation du développement

### Version 1 – Première solution fonctionnelle

- Serveur DNS opérationnel.
- Blacklist fonctionnelle.
- Réponse DNS de blocage.
- Mode whitelist expérimental.
- Interface d'administration simple et protégée.
- Modification des règles depuis l'application.
- Communication avec BIND9.

### Version 2 – Respect complet du cahier des charges

- Combinaison et importation des blacklists.
- Listes personnalisées.
- Exceptions.
- Profils de filtrage.
- Mode whitelist complet.
- Journaux et statistiques.
- Comptes et droits d'accès.
- Pages publiques et individuelles.
- HTTPS.
- Protection des données et RGPD.

### Version 3 – Améliorations facultatives

- Amélioration du design.
- Graphiques supplémentaires.
- Export des statistiques.
- Automatisation avancée du déploiement.
- Fonctionnalités supplémentaires pertinentes.

La version 2 constitue notre objectif obligatoire. La version 3 sera réalisée uniquement si le temps le permet.

## 9. Gestion des droits

| Fonctionnalité | Public | Utilisateur authentifié | Administrateur |
|---|---|---|---|
| Statistiques globales | Oui | Oui | Oui |
| Statistiques individuelles | Non | Ses données | Oui |
| Journaux individuels | Non | À confirmer | Oui |
| Journaux globaux | Non | Non | Oui |
| Gestion des listes | Non | Non | Oui |
| Gestion des groupes | Non | Non | Oui |
| Gestion des comptes | Non | Non | Oui |
| Configuration DNS | Non | Non | Oui |

Les droits de consultation des journaux individuels devront être confirmés avec le professeur.

Les autorisations seront vérifiées côté serveur, indépendamment de l'affichage des boutons dans l'interface.

## 10. Organisation du travail sur GitHub

Nous utiliserons un dépôt privé commun.

Les branches principales seront :

- main : version stable.
- develop : intégration du projet.
- feature/dns : configuration et filtrage DNS.
- feature/backend : backend et base de données.
- feature/frontend : interfaces web.
- feature/security : sécurité et déploiement.
- feature/statistics : journaux et statistiques.

Les modifications seront intégrées à travers des Pull Requests et relues par un autre membre.

Les tâches seront suivies dans GitHub Issues et GitHub Projects.

Un point quotidien permettra de présenter les avancées, les difficultés et les prochaines actions.

Les mots de passe, clés privées, clés RNDC, secrets et journaux contenant des données personnelles ne seront jamais déposés dans GitHub.

## 11. Suivi d'avancement

Pour chaque tâche réalisée, nous documenterons :

- L'objectif de la tâche.
- Le mécanisme technique étudié.
- Les outils utilisés.
- La justification des choix.
- Les configurations réalisées.
- Les commandes exécutées.
- Les résultats attendus.
- Les résultats réellement obtenus.
- Les difficultés rencontrées.
- Les solutions apportées.
- Les prochaines étapes.

Un bilan hebdomadaire sera préparé pour le professeur.

Nous présenterons les difficultés et les décisions techniques comme dans le cadre d'un projet réalisé pour un client.

## 12. Livrables attendus

- Code source complet.
- Application opérationnelle.
- Fichiers de configuration BIND9.
- Configuration Nginx.
- Fichiers des services systemd.
- Scripts d'installation et de déploiement.
- Documentation des paramètres système.
- Schémas d'architecture.
- Modèle de données.
- Résultats des tests.
- États d'avancement.
- Guide de déploiement.
- Rapport final au format PDF.
- Présentation de soutenance.

## 13. Critères de réussite

Le projet sera considéré comme réussi lorsque :

- Le serveur DNS fonctionne normalement.
- Les mécanismes de filtrage répondent au cahier des charges.
- L'application permet de piloter BIND9 sans réécrire le protocole DNS.
- Les profils de filtrage sont correctement différenciés.
- Les journaux et statistiques sont exploitables.
- Les droits d'accès sont respectés.
- Les communications web sont sécurisées.
- Les données personnelles sont protégées.
- Le déploiement est documenté et reproductible.
- Les trois membres comprennent et peuvent justifier les choix techniques.

## 14. Points techniques à valider

- Fonctionnement strict du mode whitelist.
- Priorité des règles RPZ et des exceptions.
- Traitement des requêtes IPv6 et des alias DNS.
- Interaction entre RPZ et DNSSEC.
- Attribution des blocages aux différentes blacklists.
- Permissions du service d'administration système.
- Droits exacts de consultation des journaux individuels.
- Durée de conservation et finalité des journaux.

Les configurations décrites dans ce plan sont prévisionnelles. Elles seront validées expérimentalement avant leur intégration définitive.
