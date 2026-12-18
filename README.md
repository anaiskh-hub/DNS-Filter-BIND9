# Projet de filtrage DNS – BIND9

**Université de Haute-Alsace – Master 2 MIAGE**

**Module :** Mise en œuvre de la sécurité informatique

**Année universitaire :** 2026/2027

## 1. Présentation du projet

L'objectif de ce projet est de développer une console web sécurisée d'administration et de supervision d'un serveur DNS BIND9, inspirée du fonctionnement de Pi-hole.

Notre application s'appuiera sur les mécanismes natifs de BIND9 pour gérer le filtrage DNS, sans réécrire le protocole DNS ni développer un nouveau serveur de résolution.

## 2. Fonctionnalités prévues

- Mise en place d'un serveur DNS avec cache.
- Gestion et importation des blacklists.
- Création de listes personnalisées.
- Combinaison de plusieurs blacklists.
- Gestion des exceptions.
- Mise en place d'un mode whitelist.
- Gestion des groupes et des profils de filtrage.
- Administration de BIND9 depuis une interface web.
- Gestion des journaux et des statistiques.
- Authentification et gestion des droits d'accès.
- Sécurisation des communications avec HTTPS.
- Protection des données conformément au RGPD.

## 3. Technologies retenues

| Technologie | Utilisation |
|---|---|
| VirtualBox | Virtualisation |
| Ubuntu Server | Système Linux |
| BIND9 | Résolution et filtrage DNS |
| RPZ | Politiques de filtrage |
| Views et ACL | Gestion des profils |
| RNDC | Administration de BIND9 |
| Python | Automatisation et intégration système |
| Flask | Application web |
| SQLite | Base de données |
| HTML, CSS, JavaScript | Interfaces web |
| Bootstrap | Présentation des interfaces |
| Chart.js | Statistiques |
| Nginx et Gunicorn | Déploiement web |
| OpenSSL | Certificat autosigné |
| systemd | Gestion des services Unix |
| GitHub | Collaboration et suivi du projet |

## 4. Infrastructure

Notre environnement sera composé de trois machines virtuelles :

| Machine | Rôle | Adresse IP prévisionnelle |
|---|---|---|
| VM 1 | Serveur DNS et application web | 192.168.56.10 |
| VM 2 | Client du premier groupe | 192.168.56.20 |
| VM 3 | Client du deuxième groupe | 192.168.56.30 |

## 5. Organisation du groupe

Le projet sera réalisé par trois étudiants sur une durée de deux semaines.

- Membre 1 : Infrastructure Linux, BIND9 et intégration système.
- Membre 2 : Backend, base de données, utilisateurs et règles de filtrage.
- Membre 3 : Interfaces web, journaux, statistiques et déploiement sécurisé.

Les tests, la sécurité, la documentation et la préparation de la soutenance seront réalisés collectivement.

## 6. Méthodologie

Nous adopterons une démarche progressive :

1. Compréhension des mécanismes techniques.
2. Installation et configuration des services.
3. Expérimentation manuelle.
4. Automatisation des configurations.
5. Développement de l'application web.
6. Intégration et sécurisation.
7. Tests et validation.
8. Documentation et préparation de la soutenance.

Chaque choix technique sera justifié et chaque fonctionnalité sera testée avant d'être considérée comme terminée.

## 7. Documentation

Le dépôt contiendra progressivement :

- PLAN_PROJET.md : plan technique détaillé.
- REPARTITION_TACHES.md : responsabilités des membres.
- PLANNING.md : planning sur 14 jours.
- Les états d'avancement.
- Les fichiers de configuration.
- Le code source.
- Les résultats des tests.
- Le guide de déploiement.
- Le rapport final et la présentation.

## 8. État du projet

Projet en cours de conception et de préparation.
