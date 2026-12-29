# EVA Unit 7 - Architecture ROS 2

## Responsable
Aya Touti - P1 : Architecture et integration ROS 2

## Environnement technique
- Windows avec WSL2
- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Python 3
- PyQt5
- Git et GitHub

## Architecture des modules

| Module | Responsable | Fonction |
|---|---|---|
| Architecture ROS 2 | P1 | Interfaces et integration |
| vehicle_sim | P2 | Simulation du vehicule et securite |
| scene_sim / map_widget | P3 | Trajectoire et obstacles |
| dashboard | P4 | Interface homme-machine |
| voice_cmd | P5 | Commande vocale |
| latency_probe | P6 | Tests et mesure de latence |

## Communication ROS 2

Les modules communiquent via des topics ROS 2.
Les types, unites et frequences sont definis dans INTERFACES.md.

## Qualite de service (QoS)

- Reliability : RELIABLE
- History : KEEP_LAST
- Depth : 10
- Durability : VOLATILE

## Lancement du systeme

    cd ~/eva_ws
    colcon build --symlink-install
    source install/setup.bash
    ros2 launch eva_dashboard eva.launch.py

## Visualisation de l'architecture

    rqt_graph

## Gestion des versions

La branche main contient la version de reference.
Chaque membre travaille sur sa branche individuelle.
P1 coordonne l'integration des contributions.

