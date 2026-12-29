![Atlantic Aquéo • Wi-Fi • 200 L](docs/banner.svg)

# Atlantic Aquéo pour Home Assistant

[![Ajouter à HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=asteroidz&repository=ha-atlantic-aqueo&category=integration)
[![Configurer dans Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=atlantic_aqueo)

**Combien de douches reste-t-il avant la prochaine chauffe ?** Cette intégration affiche les mesures que Cozytouch transmet pour l’Aquéo vertical mural 200 L, référence **154117**, modèle réseau **391**. Elle utilise le Wi-Fi du ballon et le cloud Atlantic. La première connexion se fait en lecture seule.

Version **0.7.0 expérimentale** · Interface française et anglaise · Tests avec réponses simulées · Lecture confirmée sur un appareil en v0.1.0. Les nouveautés de la v0.7.0 restent à valider sur matériel.

## Modifier les plages · expérimental

Note les horaires actuels dans Cozytouch avant le premier essai. Après redémarrage de HA et actualisation sans cache, ouvre **Plages personnalisées → Modifier les plages**. Le pilotage et les horaires personnalisés doivent être activés. Les paramètres du modèle doivent correspondre au profil validé en lecture (3 plages, minimum 480 min, pas et durée minimale de 15 min). Le mode Éco+ peut rester sélectionné.

Choisis un jour. Une plage ne franchit pas minuit. Pour programmer une nuit du lundi au mardi, la partie avant minuit appartient au lundi et la partie après minuit au mardi. Chaque journée doit rester à 8 h minimum. Choisis 24:00 pour la fin de journée. Les chevauchements sont refusés. Les plages jointives sont fusionnées. Change de jour uniquement après avoir enregistré, sinon ton brouillon sera perdu.

Touche **Modifier heure par heure** pour remplir ou vider une heure entière. Les menus permettent ensuite un réglage au quart d’heure. Sélectionne les jours de destination individuellement ou avec Lun–Ven, Week-end ou 7 jours. Le jour modèle est coché au départ. Les raccourcis remplacent la sélection.

**Enregistrer** applique le même programme aux jours sélectionnés qui diffèrent du modèle modifié. Chaque écriture est précédée et suivie d’une vérification. Si une confirmation échoue, les jours déjà traités restent modifiés. Vérifie le jour indiqué dans Cozytouch avant de reprendre.

## Suivi du jour et alerte facultative

Déplie **Énergie et mesures**. Les deux capteurs du jour estiment les kWh et les minutes de chauffe (au moins 100 W) à partir de la puissance remontée. Ils repartent à zéro au premier relevé après minuit local. Les interruptions de plus de cinq minutes sont ignorées. La première journée commence à l’installation. Dans l’éditeur de carte, indique ton tarif fixe TTC en €/kWh ou ajoute `price_kwh: 0.20` en YAML pour afficher le coût estimé hors abonnement. Laisse vide pour le masquer.

Pour signaler une chauffe continue prolongée, copie `blueprints/chauffe_prolongee.yaml` dans `/config/blueprints/automation/atlantic_aqueo/`, recharge les automatisations puis crée une automatisation depuis ce modèle. Choisis le capteur binaire de chauffe, le délai (8 h par défaut) et ton action de notification. Un redémarrage réinitialise le délai. Cette alerte ne commande pas le ballon.

L’action HA `atlantic_aqueo.set_day_schedule` cible le water_heater. Fournis `day` (1 lundi à 7 dimanche), `expected` (valeur du jour dans weekly_slots) et `slots` (nouvelle liste de paires en minutes). La carte prépare ces paramètres automatiquement.

## Historique des valeurs

Touche une mesure ou son libellé pour ouvrir la fiche native Home Assistant du capteur associé. Sur le dessin, touche une des trois températures. La jauge ouvre la réserve, le badge ouvre l’état de chauffe et le texte Mode de chauffe ouvre le mode. La tuile Consigne ouvre la fiche du ballon. Son historique reste accessible dans Énergie et mesures. Au clavier, utilise Tab puis Entrée ou Espace.

Les courbes dépendent des données enregistrées dans Home Assistant. La carte ne recrée pas les données absentes. Après mise à jour, redémarre Home Assistant et actualise la page sans cache.

## Planning dans la carte

Après mise à jour, redémarre Home Assistant et recharge la page sans cache. Déplie **Plages personnalisées**. La colonne en surbrillance indique le jour courant et le trait orange indique l’heure du serveur Home Assistant. Vérifie que le fuseau de Home Assistant correspond au ballon. La couleur indique une plage horaire, pas la consommation réelle. Une colonne avec ? signifie que les données manquent.

La carte affiche le début ou la fin de la plage et le délai correspondant en mode personnalisé, même en Éco+. Elle tient compte des plages contiguës à minuit. Les autres modes montrent les créneaux mémorisés sans supposer leur activation. La modification est disponible pour le profil compatible décrit ci-dessus. Le ballon publie les attributs schedule_mode et weekly_slots (lundi à dimanche, minutes depuis minuit). Ces horaires peuvent être enregistrés dans l’historique Home Assistant. Ne partage pas de diagnostic public.

## Plages personnalisées · 0.7.0

Laisse le ballon en Éco+ avec les horaires habituels. Après un relevé réussi, ouvre la fiche du ballon et choisis **Télécharger les diagnostics**. Dans le JSON, vérifie que `data.poll_ok` et `data.online` valent true. Le bloc `data.schedule_raw` reprend les valeurs disponibles au dernier relevé, sans nouvelle requête ni écriture. Les clés 87 et 230 renseignent les modes. Les séries 237 à 243 et 245 à 251 permettent de comparer les programmes hebdomadaires et créneaux. Le format reste à confirmer. Une clé absente ne signifie pas que le jour est libre.

Pour une analyse privée, partage seulement ce bloc après relecture. Le diagnostic peut révéler tes habitudes. La carte et les commandes de température sont inchangées.

## Installation

Home Assistant **2026.2** ou plus récent et un ballon déjà visible dans l’application Cozytouch sont nécessaires.

1. Dans HACS, ouvre **⋮ → Dépôts personnalisés** et ajoute `https://github.com/asteroidz/ha-atlantic-aqueo` comme **Intégration**. Le premier bouton ci-dessus ouvre ce formulaire lorsque le dépôt est public.
2. Télécharge **Atlantic Aquéo** et redémarre Home Assistant.
3. Dans **Paramètres → Appareils et services → Ajouter une intégration**, recherche **Atlantic Aquéo**. Saisis tes identifiants Cozytouch dans Home Assistant, puis sélectionne le ballon.
4. Ouvre la fiche de l’appareil et compare les valeurs avec Cozytouch. Les mesures se rafraîchissent toutes les deux minutes.

**Installation manuelle** · Décompresse le projet et copie uniquement le dossier `custom_components/atlantic_aqueo` dans le dossier `custom_components` de ta configuration. Vérifie que le fichier `/config/custom_components/atlantic_aqueo/manifest.json` existe puis reprends à l’étape 2 pour le redémarrage, sans téléchargement HACS.

**Tu utilises déjà Overkiz ?** Garde-le installé avec tes radiateurs. Le domaine `atlantic_aqueo` est indépendant. Home Assistant charge Overkiz comme dépendance pour réutiliser sa version de la bibliothèque pyoverkiz et ses paramètres de connexion Atlantic. Les appels Magellan utilisent une session logique séparée. Aucun fichier de `cozytouch` ou d’`overkiz` n’est remplacé.

## Carte Atlantic Aquéo · v0.7.0

La carte est livrée dans le composant. Conserve ton entrée, mets à jour via HACS, redémarre Home Assistant et actualise complètement la page ou relance l’application. Aucune dépendance Mushroom ni seconde installation HACS.

1. Ouvre ton tableau de bord en modification et choisis **Ajouter une carte**.
2. Cherche **Atlantic Aquéo**, sélectionne ton chauffe-eau et enregistre. Si plusieurs ballons sont présents, vérifie le choix avant de tester le Boost.
3. Pour personnaliser le titre ou la pièce, utilise l’éditeur de code. Remplace l’identifiant ci-dessous par celui de ton entité chauffe-eau. La pièce est récupérée automatiquement si tu omets `room`.

```yaml
type: custom:atlantic-aqueo-card
entity: water_heater.atlantic_aqueo_200_l_ballon
name: Atlantic Aquéo
room: Salle de bain
```

La cuve représente les trois températures. La jauge indique le pourcentage d’eau chaude disponible. La section **Énergie et mesures** affiche le cumul électrique depuis la mise en service du capteur et la chaleur stockée. Une donnée absente est affichée par un tiret.

Les boutons suivent les options de pilotage et les modes déclarés par le ballon. Ils envoient des commandes réelles. Après une commande, la carte attend les états de Home Assistant pour afficher le changement. Les entités liées sont listées dans l’attribut `aqueo_entities` du ballon.

**Carte introuvable** — Vérifie que le composant 0.7.0 a démarré, puis recharge le navigateur sans cache. La ressource servie automatiquement est `/atlantic_aqueo/atlantic-aqueo-card.js?v=0.7.0`. Si le chargement automatique échoue et que cette adresse renvoie bien le JavaScript, ajoute-la comme module JavaScript dans les ressources du tableau de bord. N’installe pas deux copies.

## Consigne manuelle · v0.7.0

Active le pilotage dans Configurer. Sélectionne Manuel et attends sa confirmation. Touche **Consigne** puis règle la cible sur le cadran natif de Home Assistant entre 50 et 65 °C. Cozytouch peut prendre quelques secondes pour actualiser la valeur. Les limites 253 et 252 peuvent réduire cette plage. L’entité water_heater accepte aussi l’action water_heater.set_temperature en Manuel. Le capteur Consigne reste informatif.

La commande expérimentale écrit uniquement la capacité 231. Vérifie le résultat dans Cozytouch après actualisation. Les attributs requested_percent (105907) et applied_percent (105906) reprennent les pourcentages renvoyés par le cloud. Le premier est affiché sur la carte en Manuel. Il ne prédit pas la nouvelle valeur avant confirmation. La réserve restante est distincte.

Après mise à jour, redémarre Home Assistant et recharge la page sans cache. Si tu as enregistré une ressource manuellement, supprime l’ancienne référence pour laisser le module automatique se charger.

## Entités selon les données disponibles

| Usage | Données du ballon | Identifiants Cozytouch |
| --- | --- | --- |
| Préparer les douches | Réserve en %, douches restantes, litres disponibles à 40 °C et capacité à 40 °C | 271, 293, 268, 270 |
| Suivre la chauffe | Chauffe active, heures creuses, Boost actif, mode en cours | 256, 283, 165, 87 |
| Consulter les températures | Consigne, bas, milieu, haut, moyenne et arrivée d’eau | 231, 264, 265, 266, 267, 280 |
| Suivre l’électricité | Puissance estimée en W et un compteur en kWh | 278 et premier compteur déclaré parmi 298, 45, 60, 46 |
| Vérifier le réseau | Signal Wi-Fi en dB | 179 |

### Nouveautés de la v0.2.0

Pour mettre à jour, conserve ton entrée et ses options. Télécharge la nouvelle version dans HACS ou remplace uniquement le dossier `custom_components/atlantic_aqueo`, puis redémarre Home Assistant. Les identifiants uniques existants restent identiques. Une automatisation utilisant l'ancienne moyenne continue donc de lire la valeur Atlantic. Choisis explicitement **Moyenne des trois sondes** pour changer de source.

- **Moyenne des trois sondes** utilise les valeurs basse, centrale et haute à poids égaux. Si une sonde manque, la moyenne reste inconnue. La mesure Atlantic 267 reste visible dans les diagnostics.
- **Chauffe** utilise 256 si présent, sinon un seuil de 100 W sur 278, choisi pour la résistance de ce modèle. Il peut exister un délai de remontée du cloud.
- **Temps restant estimé en chauffe** donne les minutes théoriques jusqu’à la consigne à puissance constante. Il reste inconnu hors chauffe. Les pertes, les soutirages et les décisions du mode Éco+ peuvent modifier le résultat.
- **Énergie thermique stockée estimée** vaut 0,2326 kWh par degré entre la moyenne et l’arrivée froide pour 200 L. Cette approximation ne représente pas une consommation électrique. Les litres à 40 °C correspondent au volume mitigé, qui peut dépasser 200 L.
- **Ballon** est une entité native `water_heater` avec température moyenne et consigne. Si le pilotage est autorisé, elle propose le même choix de modes que le sélecteur. La consigne se règle en mode Manuel.

### Énergie électrique

Dans le tableau de bord Énergie, rubrique appareils individuels, sélectionne uniquement **Consommation électrique estimée**. Le capteur cumule la puissance 278 entre deux relevés, en utilisant la valeur du début de chaque intervalle. Il démarre à zéro à la première installation de la v0.2.0, sans reconstituer la veille. Le dernier total enregistré est restauré après redémarrage. Les périodes indisponibles et les intervalles supérieurs à cinq minutes sont ignorés. Une panne, une mesure figée ou un changement de chauffe entre deux lectures peut fausser le total.

La valeur 59 est affichée séparément en diagnostic selon l’hypothèse Wh → kWh du projet communautaire. Son unité et son évolution restent à vérifier sur l’Aquéo. Les anciens compteurs 298, 45, 60 ou 46 restent disponibles si présents. Ne cumule pas deux mesures du même appareil.

### Pilotage facultatif

Dans **Configurer**, active le pilotage si les valeurs concordent. Vérifie le résultat de la première commande dans Cozytouch. Un changement de mode peut modifier les horaires de chauffe.

- **Mode** permet de choisir Manuel, Éco+ ou Programmation selon les modes disponibles. La programmation existante reste gérée dans Cozytouch.
- **Boost** envoie Marche ou Arrêt si le ballon expose la commande binaire attendue.
- Chaque commande vérifie l’appareil choisi, son modèle et la fonction demandée. Elle attend la réponse d’exécution du cloud avant de relire l’état. Le cloud peut encore afficher l’ancienne valeur pendant un cycle.
- L’absence globale et les commandes de radiateurs sont exclues.

## Une alerte quand la réserve descend

Le [modèle d’automatisation](blueprints/reserve_basse.yaml) propose une alerte réglable, avec un seuil initial de 25 % pendant cinq minutes. Il n’active jamais la chauffe de lui-même. [Importer le modèle après publication](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fasteroidz%2Fha-atlantic-aqueo%2Fblob%2Fmain%2Fblueprints%2Freserve_basse.yaml).

Choisis le capteur **Eau chaude restante** et une action, par exemple une notification sur ton téléphone. Tu peux aussi copier le fichier dans `/config/blueprints/automation/atlantic_aqueo/` et recharger les automatisations. Ce modèle est fourni séparément du composant HACS.

## Dépannage et confidentialité

- **Aucun appareil détecté** — Vérifie le compte dans l’application. Les Aquéo 150 L, les modèles sur socle et les radiateurs sont volontairement filtrés. Si le cloud identifie différemment ton appareil, le nom seul ne suffit pas à l’autoriser.
- **Capteur absent** — Laisse le ballon se reconnecter au Wi-Fi, puis recharge l’intégration pour découvrir les nouvelles mesures. Un capteur indisponible ne signifie pas que la réserve est vide.
- **Commande non confirmée** — Vérifie d’abord l’application. Une commande dont la réponse a expiré peut avoir abouti. Elle n’est jamais renvoyée automatiquement.
- **Connexion** — Les identifiants Cozytouch sont stockés dans l’entrée de configuration Home Assistant pour renouveler la session. Protège cette configuration et ses sauvegardes. Une réponse de découverte peut inclure tous les appareils du compte. L’intégration filtre cette réponse localement.
- **Signaler un souci** — Depuis la fiche de l’intégration, télécharge les diagnostics. Les diagnostics incluent désormais les horaires personnels. Ne les publie pas sur GitHub. Relis-le avant partage. Ne joins jamais de sauvegarde HA, de journal complet ni d’identifiants.
- **Retirer le composant** — Supprime l’entrée Atlantic Aquéo, puis le téléchargement HACS ou le dossier `atlantic_aqueo` et redémarre. Les entrées Overkiz restent en place.

## Développement

Tests hors ligne avec Python 3.13 et Home Assistant 2026.2.3. Depuis la racine, dans un environnement virtuel vide, exécute les commandes suivantes.

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q
ruff check . && ruff format --check .
```

Le projet utilise [pyoverkiz](https://github.com/iMicknl/python-overkiz-api) via l’intégration native. Le protocole et les numéros de capacités s’appuient sur les observations du projet communautaire [gduteil/cozytouch](https://github.com/gduteil/cozytouch), notamment [son catalogue](https://github.com/gduteil/cozytouch/blob/main/custom_components/cozytouch/model_catalogue.py) et [ses tables de capacités](https://github.com/gduteil/cozytouch/blob/main/custom_components/cozytouch/capability_table.py). Le code de cette intégration est une implémentation indépendante sous licence MIT.

Projet communautaire sans affiliation avec Atlantic. L’API utilisée peut évoluer à tout moment.
