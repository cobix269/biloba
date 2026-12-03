# Fichiers de fabrication

| Version | Plans | Notice et repères |
| --- | --- | --- |
| Kraft, 22 niveaux — encoches 1,20 mm | [12 planches DXF A3 (ZIP)](Biloba-kraft-1.20mm-DXF.zip) | [Montage en 8 pages](../notice/Biloba-montage-pas-a-pas.pdf) |
| Kraft, 22 niveaux — variante 1,00 mm | [12 planches DXF A3 et éprouvette (ZIP)](Biloba-kraft-22-niveaux-DXF.zip) | [Montage en 8 pages](../notice/Biloba-montage-pas-a-pas.pdf) · [Inventaire](kraft-22-niveaux/Inventaire.txt) · [Orientation vue du dessus](../notice/Sens-vu-du-dessus.png) |
| Variante à tige fine | [Éprouvette](dxf/00_essai.dxf) · [Planche 1](dxf/01_planche.dxf) · [Planche 2](dxf/02_planche.dxf) · [Planche 3](dxf/03_planche.dxf) | [Notice de la variante](../notice/Notice-version-tige.pdf) · [Source paramétrique](ginkgo.py) |
| Tracés SVG | [Éprouvette 1 mm](svg/essai-1mm.svg) · [Éprouvette variante à tige](svg/00_essai.svg) · [Planche 1](svg/01_planche.svg) · [Planche 2](svg/02_planche.svg) · [Planche 3](svg/03_planche.svg) | Fichiers de tracé pour la préparation des essais |

Les planches à **1,20 mm** correspondent à la largeur d’encoche retenue dans le carnet d’atelier. La variante nominale à **1,00 mm** est aussi fournie avec son éprouvette. Vérifier l’ajustement sur une chute du matériau avant de lancer les planches. La variante à tige fine est documentée pour une plaque de 4 mm avec des encoches nominales de 3,95 mm.

Importer les plans en millimètres à l’échelle 1:1, vérifier les opérations de repérage et de coupe, puis commencer par l’éprouvette de la version choisie. Pour la variante à tige, le script prend en arguments le dossier de sortie et la largeur d’encoche. Dépendances Python détaillées dans sa notice.
