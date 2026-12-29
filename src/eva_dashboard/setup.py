import os
from glob import glob

from setuptools import find_packages, setup

package_name = "eva_dashboard"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Equipe EVA",
    maintainer_email="equipe@example.com",
    description="Tableau de bord et IHM du vehicule EVA",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "vehicle_sim = eva_dashboard.vehicle_sim:main",
            "scene_sim = eva_dashboard.scene_sim:main",
            "dashboard = eva_dashboard.dashboard:main",
            "voice_cmd = eva_dashboard.voice_cmd:main",
            "latency_probe = eva_dashboard.latency_probe:main",
        ],
    },
)
