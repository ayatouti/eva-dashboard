# EVA – Tableau de bord ROS 2 + Qt (Unité 7, mini-projet)

Tableau de bord du véhicule EVA : vitesse, batterie, trajectoire, obstacles, mode de conduite, alertes, commande vocale. Les modules du véhicule sont **simulés** pour développer sans le banc.

Le contrat entre les briques est dans [`docs/INTERFACES.md`](docs/INTERFACES.md). **Lisez-le avant de coder.**

## Installation (Ubuntu 24.04)

1. Installer ROS 2 Jazzy Desktop (voir la doc officielle) puis :
   ```bash
   sudo apt install ros-dev-tools git python3-pyqt5 python3-venv libportaudio2
   echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
   ```
2. Pour la voix (P5) uniquement, un environnement virtuel **hors du workspace** :
   ```bash
   python3 -m venv --system-site-packages ~/eva_venv
   source ~/eva_venv/bin/activate
   pip install vosk sounddevice numpy
   ```
   Télécharger `vosk-model-small-fr-0.22` depuis la page des modèles de Vosk et le décompresser dans `~/`. Si vous utilisez ce venv, activez-le **avant** `colcon build` et avant de lancer les nœuds.

## Compiler et lancer

```bash
cd eva_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch eva_dashboard eva.launch.py             # sans la voix
ros2 launch eva_dashboard eva.launch.py voice:=true # avec la voix
```

Après chaque nouveau terminal : `source install/setup.bash` dans `eva_ws`.
Avec `--symlink-install`, modifier un fichier Python ne demande pas de recompiler. Ajouter un nouveau fichier ou un point d'entrée dans `setup.py`, si.

Lancer un seul nœud : `ros2 run eva_dashboard vehicle_sim` (ou `scene_sim`, `dashboard`, `voice_cmd`, `latency_probe`).

## Qui fait quoi

| Rôle | Fichiers dont vous êtes propriétaire |
|---|---|
| P1 Chef de projet / intégration | `launch/eva.launch.py`, `docs/`, `README.md`, `setup.py`, `package.xml` |
| P2 Simulation véhicule et logique de mode | `eva_dashboard/vehicle_sim.py` |
| P3 Scène et carte 2D | `eva_dashboard/scene_sim.py`, `eva_dashboard/map_widget.py` |
| P4 Tableau de bord Qt | `eva_dashboard/dashboard.py` |
| P5 Commande vocale | `eva_dashboard/voice_cmd.py`, `test/test_voice_parse.py` |
| P6 Tests, latence, ergonomie | `eva_dashboard/latency_probe.py`, plus un dossier `docs/tests/` à créer |

Les squelettes **fonctionnent déjà** (version minimale). Chacun améliore son propre fichier sans casser le contrat.

## Travailler avec Git

1. P1 crée le dépôt distant et ajoute les 5 autres personnes.
2. Chacun : `git clone ...` puis `git checkout -b p4-dashboard` (une branche par rôle).
3. Commits petits et fréquents, message clair (« dashboard : ajout jauge de batterie »).
4. `git push` de sa branche, puis *pull request* vers `main`, relue par P1.
5. Ne pas pousser directement sur `main`. Ne modifier que ses propres fichiers ; pour un autre fichier, demander au propriétaire.
6. Avant de commencer à travailler : `git pull origin main` et `git merge main` dans sa branche.

## Tester

```bash
ros2 run eva_dashboard latency_probe --ros-args -p trials:=30   # avec vehicle_sim lancé
colcon test --packages-select eva_dashboard
```
