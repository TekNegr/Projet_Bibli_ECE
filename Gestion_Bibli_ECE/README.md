# Gestion Bibliothèque ECE

Un système complet de gestion de bibliothèque construit avec Python, doté d'une interface graphique pour gérer les livres, les utilisateurs et les emprunts.
Créé par Henintsoa RAMAKAVELO 

## Description

Cette application permet aux utilisateurs de gérer une bibliothèque numérique, incluant l'ajout, l'édition et la recherche de livres, la gestion des comptes utilisateurs (lecteurs et bibliothécaires), et la gestion des emprunts et retours de livres. Elle implémente les principes de la programmation orientée objet et utilise SQLite pour la persistance des données.

## Fonctionnalités

- **Gestion des Livres** : Ajouter, modifier, supprimer et rechercher des livres par titre, auteur, catégorie ou disponibilité.
- **Gestion des Utilisateurs** : Support pour deux rôles d'utilisateurs - Lecteurs (peuvent emprunter des livres) et Bibliothécaires (peuvent gérer les livres).
- **Système d'Emprunt** : Suivre les prêts de livres avec enregistrement automatique des dates et fonctionnalité de retour.
- **Recherche et Filtrage Avancés** : Filtrer les livres par plusieurs critères et trier les résultats.
- **Authentification Utilisateur** : Système de connexion avec contrôle d'accès basé sur les rôles.
- **Interface Graphique** : Interface GUI intuitive basée sur Tkinter avec navigation entre différentes sections.
- **Persistance de Base de Données** : Base de données SQLite pour stocker toutes les données.

## Installation

1. Assurez-vous d'avoir Python 3.x installé sur votre système.
2. Clonez ou téléchargez les fichiers du projet.
3. Installez les dépendances requises (si des dépendances supplémentaires sont nécessaires au-delà de la bibliothèque standard) :
   ```
   pip install tk
   ```
   Note : Tkinter est généralement inclus avec les installations Python.

## Utilisation

1. Lancez l'application :
   ```
   python main.py
   ```

2. L'application se lancera avec un écran de connexion. Inscrivez-vous pour un nouveau compte ou connectez-vous avec des identifiants existants.

3. Naviguez dans l'interface :
   - **Accueil** : Tableau de bord principal basé sur le rôle de l'utilisateur.
   - **Parcourir** : Rechercher et filtrer les livres, emprunter des livres (pour les lecteurs), ou gérer les livres (pour les bibliothécaires).
   - **Emprunt** : Voir les emprunts actuels et passés.
   - **Détails** : Modifier les informations utilisateur ou voir des informations détaillées sur les livres/utilisateurs/emprunts.
   - **Crédits** : Voir les crédits de l'application et les informations de licence.

4. Pour l'inspection de la base de données, utilisez l'extension SQLite de VSCode avec le fichier `-- SQLite.sql` pour voir et tester la base de données.

## Technologies Utilisées

- **Python** : Langage de programmation principal
- **Tkinter** : Framework GUI
- **SQLite** : Base de données pour le stockage des données
- **JSON** : Gestion des fichiers de configuration

## Structure du Projet

```
.
├── main.py                 # Point d'entrée de l'application
├── credits.txt             # Crédits et licences de l'application
├── README.md               # Ce fichier
├── TODO.md                 # Tâches de développement
├── Sujet.MD                # Spécifications du projet
├── app/
│   ├── app.py              # Classe principale de l'application
│   ├── gui.py              # Composants GUI et fenêtres
│   ├── back.py             # Logique backend et opérations de base de données
│   ├── imports.py          # Déclarations d'importation
│   ├── settings.json       # Configuration de l'application
│   └── -- SQLite.sql       # Schéma de base de données et requêtes
└── library.db              # Fichier de base de données SQLite
```

## Licence

Ce projet est sous licence :
- Licence PSF (Python)
- Domaine Public (SQLite)

## Auteurs

Développé dans le cadre du projet de gestion de bibliothèque ECE.

## Contribution

Il s'agit d'un projet éducatif. Pour les améliorations, consultez TODO.md pour les fonctionnalités planifiées.
