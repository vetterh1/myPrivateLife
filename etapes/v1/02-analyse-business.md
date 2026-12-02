## 1. Objectif du produit
Offrir une vue annuelle en un coup d'œil de la vie personnelle d'un couple — bons moments, périodes difficiles, activités individuelles — pour garder une trace vivante et lisible de l'année.

## 2. Utilisateurs visés et leur besoin
- **Le couple lui-même** (2 personnes) : consulter facilement leur année, repérer les pics d'activité, les périodes d'absence ou de maladie, et distinguer ce qui est vécu à deux ou seul.
- **Besoin clé** : une lecture immédiate, sans manipulation, sur une page publique et gratuite — les données évoluant régulièrement (décembre 2026, janvier 2027…), la mise à jour doit rester ultra-simple.

## 3. Fonctionnalités

**MVP (1ère itération) :**
- Vue annuelle 2026 en carte de chaleur : 12 mois × les jours de chaque mois
- **Périodes en fond** de cellule (couleur dédiée + commentaire visible)
- **Événements en premier plan** : intensité visuelle selon la note (* à ***, ** par défaut)
- **Labels d'événement** : couple (par défaut), individuel (`tl`, `tc`), nocturne (`nui`), et tout autre label futur affiché tel quel (extensible sans développement)
- Données chargées depuis un **fichier de données unique** livré avec l'application (pas de base de données)
- Site **public, lecture seule**, hébergé gratuitement
- Structure pensée pour accueillir 2027 et les années suivantes

**Reporté (itérations futures) :**
- Connexion / espace privé (login)
- Ajout ou modification des données via une interface (édition)
- Vue mensuelle ou journalière détaillée
- Filtres par label, par type (couple vs individuel), par note
- Statistiques (nombre d'événements par mois, répartition des labels…)

## 4. Critères de succès mesurables
- 100 % des jours de 2026 affichés, sans cellule vide
- Toutes les périodes visibles en fond, tous les événements visibles avec note et labels corrects
- Temps de chargement de la vue annuelle < 2 secondes
- Mise à jour des données (ex. : décembre 2026) réalisable en < 5 minutes en modifiant uniquement le fichier de données
- Ajout d'un nouveau label réalisable sans aucun développement (juste une nouvelle valeur dans les données)
- Aucun défaut d'affichage quand une période et un événement se superposent le même jour

## ✅ PRÊT