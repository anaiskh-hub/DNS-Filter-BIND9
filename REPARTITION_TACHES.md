# Répartition des tâches – Projet DNS BIND9
## 1.  – Infrastructure, DNS et intégration système

### Tâche 1 : Préparation de l'infrastructure

- [ ] Créer la machine virtuelle Ubuntu Server.
- [ ] Créer les deux machines virtuelles clientes.
- [ ] Configurer les interfaces réseau.
- [ ] Attribuer les adresses IP fixes.
- [ ] Vérifier la communication entre les machines.
- [ ] Configurer l'accès SSH.

### Tâche 2 : Installation et configuration de BIND9

- [ ] Installer BIND9 et les outils DNS.
- [ ] Configurer la résolution récursive.
- [ ] Vérifier le fonctionnement du cache.
- [ ] Configurer les restrictions d'accès au serveur DNS.
- [ ] Comprendre le fonctionnement du daemon named.
- [ ] Configurer RNDC.
- [ ] Tester la résolution DNS avec dig.

### Tâche 3 : Mise en place du filtrage

- [ ] Comprendre le fonctionnement des RPZ.
- [ ] Créer une première blacklist.
- [ ] Retourner 0.0.0.0 pour les domaines bloqués en IPv4.
- [ ] Traiter les requêtes IPv6 et les autres types DNS.
- [ ] Gérer les sous-domaines.
- [ ] Combiner plusieurs blacklists.
- [ ] Gérer les exceptions.
- [ ] Mettre en place le mode whitelist.
- [ ] Tester la priorité des règles.
- [ ] Configurer les Views et ACL.
- [ ] Associer les clients aux profils de filtrage.

### Tâche 4 : Intégration système

- [ ] Développer le générateur de fichiers RPZ.
- [ ] Générer les configurations des profils.
- [ ] Développer le service DNS Manager.
- [ ] Valider les fichiers avec named-checkconf et named-checkzone.
- [ ] Appliquer les configurations avec RNDC.
- [ ] Gérer les erreurs.
- [ ] Conserver la dernière configuration valide.
- [ ] Restreindre les permissions système.

### Tâche 5 : Journalisation DNS

- [ ] Activer les journaux BIND9.
- [ ] Configurer les catégories queries et rpz.
- [ ] Identifier les informations disponibles.
- [ ] Fournir des exemples de journaux de test au membre 3.

### Livrables de l'étape 1

- Serveur DNS opérationnel.
- Infrastructure réseau fonctionnelle.
- Fichiers de configuration BIND9.
- Générateur des règles de filtrage.
- Service DNS Manager.
- Documentation des paramètres système.
- Résultats des tests DNS.
- Documentation des commandes RNDC.

### Connaissances à maîtriser

DNS, cache, récursion, forwarders, fichiers de zone, RPZ, Views, ACL, RNDC, daemon, systemd et permissions Unix.

---

## 3. Backend, base de données et administration

### Tâche 1 : Initialisation du backend

- [ ] Installer Python et Flask.
- [ ] Créer l'environnement virtuel Python.
- [ ] Organiser la structure du backend.
- [ ] Préparer le fichier requirements.txt.
- [ ] Configurer SQLAlchemy.
- [ ] Initialiser SQLite.

### Tâche 2 : Conception de la base de données

Créer les tables nécessaires à la gestion des :

- [ ] Utilisateurs.
- [ ] Rôles.
- [ ] Groupes.
- [ ] Clients et adresses IP.
- [ ] Blacklists et whitelists.
- [ ] Domaines.
- [ ] Associations entre groupes et listes.
- [ ] Exceptions.
- [ ] Journaux DNS.
- [ ] Versions de configuration.
- [ ] Journaux d'audit.

Le modèle de données sera validé collectivement avant son utilisation.

### Tâche 3 : Gestion des règles de filtrage

- [ ] Créer, modifier et supprimer les listes.
- [ ] Ajouter et supprimer des domaines.
- [ ] Importer des blacklists depuis des fichiers.
- [ ] Vérifier la validité des domaines.
- [ ] Supprimer les doublons.
- [ ] Gérer les exceptions.
- [ ] Associer plusieurs listes à un groupe.
- [ ] Gérer les modes blacklist et whitelist.

### Tâche 4 : Gestion des utilisateurs et sécurité

- [ ] Développer l'authentification.
- [ ] Hacher les mots de passe.
- [ ] Gérer les sessions.
- [ ] Mettre en place les rôles.
- [ ] Restreindre les routes administrateur.
- [ ] Restreindre l'accès aux données individuelles.
- [ ] Protéger les formulaires contre les attaques CSRF.
- [ ] Prévenir les injections SQL.
- [ ] Limiter les tentatives de connexion.
- [ ] Enregistrer les actions administratives.

### Tâche 5 : Communication avec BIND9

- [ ] Définir avec le membre 1 le format des règles à transmettre.
- [ ] Communiquer avec le service DNS Manager.
- [ ] Déclencher l'application des configurations.
- [ ] Récupérer le résultat des opérations.
- [ ] Gérer les configurations en attente, appliquées ou en erreur.
- [ ] Empêcher l'exécution de commandes arbitraires.

### Livrables de l'étape 2

- Backend Flask fonctionnel.
- Modèle relationnel de la base de données.
- Gestion des comptes et des droits.
- Gestion des listes et des groupes.
- Intégration avec DNS Manager.
- Tests du backend.
- Documentation des routes et des fonctionnalités.

### Connaissances à maîtriser

Flask, SQLAlchemy, SQLite, authentification, autorisation, RBAC, sessions, hachage, CSRF, injections SQL et communication entre processus.

---

## 4.  Interfaces, supervision et déploiement sécurisé

### Tâche 1 : Conception des interfaces

- [ ] Préparer les maquettes.
- [ ] Définir la navigation.
- [ ] Créer une structure HTML commune.
- [ ] Intégrer Bootstrap.
- [ ] Préparer les formulaires.

### Tâche 2 : Espace administrateur

- [ ] Créer la page de connexion.
- [ ] Créer le tableau de bord.
- [ ] Créer les pages de gestion des blacklists.
- [ ] Créer les pages de gestion des whitelists.
- [ ] Créer la page de gestion des exceptions.
- [ ] Créer la page de gestion des groupes.
- [ ] Créer la page de gestion des utilisateurs.
- [ ] Créer la page de consultation des journaux.
- [ ] Afficher l'état des configurations DNS.

### Tâche 3 : Espaces public et individuel

- [ ] Créer une page publique de statistiques globales.
- [ ] Créer un espace individuel authentifié.
- [ ] Afficher uniquement les données autorisées.
- [ ] Vérifier la confidentialité des informations affichées.

### Tâche 4 : Collecte des journaux

- [ ] Étudier les journaux produits par BIND9.
- [ ] Développer le service DNS Collector.
- [ ] Extraire les dates et heures.
- [ ] Extraire les adresses IP sources.
- [ ] Extraire les domaines demandés.
- [ ] Identifier les blocages et les listes concernées.
- [ ] Enregistrer les événements dans la base de données.
- [ ] Éviter les doublons lors de la collecte.
- [ ] Gérer la rotation des journaux.

### Tâche 5 : Statistiques

- [ ] Calculer le nombre de requêtes.
- [ ] Calculer le nombre de requêtes bloquées.
- [ ] Calculer le taux de blocage.
- [ ] Calculer les statistiques par groupe.
- [ ] Calculer les statistiques individuelles.
- [ ] Afficher les résultats avec Chart.js.

### Tâche 6 : Déploiement sécurisé

- [ ] Installer Nginx et Gunicorn.
- [ ] Générer le certificat autosigné avec OpenSSL.
- [ ] Configurer HTTPS.
- [ ] Protéger la clé privée.
- [ ] Configurer la communication avec Gunicorn.
- [ ] Configurer les services systemd.
- [ ] Participer à la configuration du pare-feu.
- [ ] Documenter les mesures liées au RGPD.
- [ ] Mettre en place une politique de conservation des journaux.

### Livrables de l'étape 3

- Interfaces web fonctionnelles.
- Tableau de bord administrateur.
- Pages publiques et individuelles.
- Service de collecte des journaux.
- Statistiques et graphiques.
- Configuration Nginx.
- Configuration HTTPS.
- Fichiers systemd.
- Documentation du déploiement.

### Connaissances à maîtriser

HTML, CSS, JavaScript, Bootstrap, Chart.js, journalisation, Nginx, Gunicorn, HTTPS, TLS, certificats autosignés et RGPD.

---


Les membres pourront commencer leurs développements avec des données fictives et des composants simulés lorsque les autres parties ne seront pas encore disponibles.



## 5. Organisation du travail sur 14 jours

| J1–J2 | VM, réseau, BIND9 | Flask, base de données, authentification | Maquettes, structure web, HTTPS |
| J3–J4 | RPZ, blacklists, exceptions | Gestion des listes et des comptes | Interfaces et étude des journaux |
| J5–J6 | Whitelist, groupes, DNS Manager | Gestion des groupes et intégration système | Collecteur et statistiques |
| J7 | Première intégration | Première intégration | Première intégration |
| J8–J10 | Tests et fonctionnalités restantes | Tests et fonctionnalités restantes | Tests et fonctionnalités restantes |
| J11–J12 | Sécurité et corrections | Sécurité et corrections | Déploiement et corrections |
| J13–J14 | Documentation et soutenance | Documentation et soutenance | Documentation et soutenance |

## 7. Organisation quotidienne

Chaque jour, nous réaliserons un point collectif de 15 à 20 minutes.

Chaque membre présentera :

- Les tâches réalisées.
- Les mécanismes techniques compris.
- Les résultats obtenus.
- Les difficultés rencontrées.
- Les besoins vis-à-vis des autres membres.
- Les prochaines tâches.

Chaque fonctionnalité terminée fera l'objet d'une vérification par un autre membre.


## 8. Responsabilités collectives

- [ ] Comprendre les besoins du professeur.
- [ ] Valider les choix techniques.
- [ ] Comprendre le fonctionnement de BIND9.
- [ ] Définir les interfaces entre les composants.
- [ ] Effectuer les tests d'intégration.
- [ ] Vérifier les mesures de sécurité.
- [ ] Vérifier la protection des données.
- [ ] Préparer les états d'avancement hebdomadaires.
- [ ] Rédiger le rapport final.
- [ ] Rédiger le guide de déploiement.
- [ ] Préparer la présentation.
- [ ] S'entraîner aux questions de soutenance.

## 9. Critères de validation d'une tâche

Une tâche sera considérée comme terminée uniquement si :

- Son fonctionnement est compris.
- Le choix technique est justifié.
- Le code ou la configuration est disponible sur GitHub.
- Les tests ont été réalisés.
- Les résultats sont documentés.
- Les mesures de sécurité nécessaires sont appliquées.
- Un autre membre a vérifié le travail.

## 11. Priorités du projet

Notre priorité est de construire une première solution fonctionnelle permettant d'administrer BIND9 depuis une interface web sécurisée.

Nous intégrerons ensuite l'ensemble des fonctionnalités obligatoires du cahier des charges.

Les améliorations visuelles et les fonctionnalités supplémentaires seront réalisées uniquement si le temps restant le permet.

Aucune fonctionnalité obligatoire ne sera considérée comme facultative.

La répartition et les échéances pourront être ajustées collectivement selon les difficultés rencontrées.
