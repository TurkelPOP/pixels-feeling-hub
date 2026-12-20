# Violet Noir — fiche Theme Studio

Cadran analogique pour **Huawei Watch GT (2018) / GT Sport**, 454 × 454 px, sans AOD (non géré par ce modèle).
Assets : dossier `assets/` (régénérables avec `python3 generate.py`).

Les intitulés exacts des menus varient selon la version de Theme Studio : suivre l'intention de chaque étape.

## 1. Créer le projet
- New → Watch face → WatchType **Smart Watch** → Resolution **454*454** → nom `VioletNoir` (ASCII uniquement).
- Si 454*454 n'apparaît pas pour ce modèle, s'arrêter et me le dire : la montre n'est peut-être plus prise en charge par l'outil.

## 2. Fond
| Calque | Image | x | y |
|---|---|---|---|
| Background | `bg/background.png` | 0 | 0 |

Le fond contient déjà les index, le logo PP sous le 12, le guichet de date, le sous-cadran et le cœur.

## 3. Aiguilles
Les trois images font 454 × 454 et pointent vers 12 h ; le pivot est au centre.

| Composant | Image | Position x,y | Centre de rotation |
|---|---|---|---|
| Hour hand | `hands/hour.png` | 0, 0 | 227, 227 |
| Minute hand | `hands/minute.png` | 0, 0 | 227, 227 |
| Second hand | `hands/second.png` | 0, 0 | 227, 227 |
| Cache-pivot (image fixe, au-dessus des aiguilles) | `hands/cap.png` (16 × 16) | 219, 219 | — |

Si l'outil demande le centre de rotation *dans l'image* plutôt qu'à l'écran, c'est aussi 227, 227.

## 4. Date (jour du mois)
- Composant **Date → Day** (2 chiffres, avec zéro initial : 01…31).
- Jeu d'images : `digits/date_0.png` … `date_9.png` (17 × 30 chacun).
- Position : **x 340, y 212**, alignement gauche, espacement 0.
- Il s'affiche dans le guichet violet à 3 h.

## 5. Rythme cardiaque
- Composant de données **Heart rate** (valeur seule, sans icône : le cœur est dans le fond).
- Jeu d'images : `digits/small_0.png` … `small_9.png` (14 × 26 chacun).
- Position : **centré sur x 227, y 330** (si l'outil ne gère que l'alignement gauche : x 213 pour 2 chiffres).
- Valeur absente (« -- ») : si l'outil demande une image, utiliser `digits/small_0.png` ou laisser vide.
- Si un composant exige une icône : `icons/heart.png` (16 × 16) à x 219, y 310.
- Zone de tap sur le sous-cadran (si proposée) → ouvrir l'app Fréquence cardiaque.

## 6. Aperçu et infos
- Cover / preview : `preview/cover.png`.
- Titre : Violet Noir · Auteur : toi · Version 1.0.

## 7. Contrôle avant export
Dans le simulateur, vérifier :
- 12:00:00, 10:08:36, 23:59:59 : aiguilles bien centrées, pas d'« orbite » ;
- dates 01, 09, 10, 31 : chiffres alignés dans le guichet ;
- BPM 45, 72, 120 et pas de mesure : chiffres centrés dans le sous-cadran.

## 8. Export
- Exporter → installer le fichier **`VioletNoir.hwt`** (et non `VioletNoir Project.hwt`).
- M'envoyer le `.hwt` pour un contrôle (`wf_assets.py inspect`) avant installation.
