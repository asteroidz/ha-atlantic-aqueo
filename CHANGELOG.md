# Historique

## 0.7.0 · Fiche Ballon et programmation hebdomadaire

- Consigne ouvre le cadran natif. Historique déplacé dans Énergie et mesures.
- Édition par heure, ajustement au quart d’heure et copie sur plusieurs jours.
- Énergie et durée du jour, tarif fixe facultatif et modèle d’alerte pour chauffe prolongée.

## 0.6.0 · Modification des plages horaires

- Édition par journée, validation côté carte et serveur, contrôle avant et après envoi. Écriture expérimentale.

## 0.5.1 · Historique des capteurs

- Accès à la fiche native depuis 17 zones au toucher, à la souris ou au clavier.

## 0.5.0 · Planning hebdomadaire en lecture seule

- Grille sur sept jours, repère horaire et délai avant le prochain changement de plage.

## 0.4.1 · Diagnostic des plages personnalisées

- Export ciblé en lecture seule des champs horaires du ballon sélectionné. Ne pas publier le diagnostic.

## 0.4.0 · Consigne manuelle

- Curseur avec validation, action native et relecture du mode avant écriture.
- Pourcentages demandé et appliqué distincts de la réserve.

## 0.3.0 · Carte Lovelace intégrée

- Enregistrement du module avec Home Assistant, sélection visuelle du ballon et découverte des entités associées.
- Affichage mobile, clair et sombre, trois sondes, animation de chauffe, réserve et détail énergétique.
- Pilotage du Boost et des modes selon les autorisations de l’intégration.

## 0.2.0 · Suivi de la chauffe

- Moyenne locale des trois sondes, mesure Atlantic conservée en diagnostic.
- État de chauffe déduit de la puissance si le champ 256 manque.
- Cumul électrique local avec restauration, mesure 59 en diagnostic.
- Durée restante théorique, chaleur stockée et douches affichées sans décimales.
- Entité water_heater avec pilotage des modes selon les permissions existantes.
- Tests avec relevés représentatifs de début et fin de chauffe et rechargement de l’intégration.

## 0.1.0 · Première version expérimentale

- Connexion à Cozytouch, sélection d’un Aquéo 200 L et reconnexion depuis Home Assistant.
- Réserve, sondes de température, compteurs et états disponibles selon le micrologiciel.
- Changement de mode et Boost sur activation explicite.
- Diagnostic limité aux identifiants de capacités et aux états techniques.
- Interface française et anglaise, icône et alerte de réserve personnalisable.

Validation sur Home Assistant 2026.2.3 avec données simulées. La compatibilité avec un ballon physique reste à confirmer.
