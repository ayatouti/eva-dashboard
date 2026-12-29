# EVA Unit 7 - Organisation du travail

## Depot GitHub

https://github.com/ayatouti/eva-dashboard

## Repartition des responsabilites

| Membre | Branche | Fichiers principaux |
|---|---|---|
| P1 | p1-architecture | launch/, docs/, configuration |
| P2 | p2-vehicle | vehicle_sim.py |
| P3 | p3-map | scene_sim.py, map_widget.py |
| P4 | p4-dashboard | dashboard.py |
| P5 | p5-voice | voice_cmd.py |
| P6 | p6-validation | latency_probe.py, test/ |

## Recuperation du projet

Apres acceptation de l'invitation GitHub :

    git clone https://github.com/ayatouti/eva-dashboard.git
    cd eva-dashboard

Chaque membre selectionne sa branche.
Exemple pour P2 :

    git switch p2-vehicle

## Compilation et lancement

    source /opt/ros/jazzy/setup.bash
    colcon build --symlink-install
    source install/setup.bash
    ros2 launch eva_dashboard eva.launch.py

## Enregistrement des modifications

    git status
    git add chemin_du_fichier_modifie
    git commit -m "Description des modifications"
    git push

## Regles de collaboration

- Ne pas modifier directement la branche main.
- Respecter le contrat INTERFACES.md.
- Respecter les types, frequences et unites des topics.
- Informer P1 avant toute modification des interfaces.
- Ne pas modifier les fichiers des autres sans coordination.
- Tester chaque modification avant publication.
- Ne jamais partager les tokens GitHub.
- Ne pas publier build/, install/ et log/.

## Integration finale

Chaque membre ouvre une Pull Request vers main.
P1 verifie la compatibilite des contributions.
P6 participe aux tests et a la validation finale.

