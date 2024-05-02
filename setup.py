"""EPWpy configuration file"""

from __future__ import annotations

from setuptools import setup, find_namespace_packages

setup(
      name="EPWpy",
      version="2024.4.25",
      python_requires=">=3.8.13",
      packages=find_namespace_packages(
          include=["EPWpy.*", 
                   "EPWpy.**.*", 
                   "examples.*",
                   "graveyard.*",
                   "test-suite.*"]),
      install_requires=[
          "matplotlib>=3.0",
          "numpy>=1.22",
          "scipy>=1.5.0",
          "spglib>=2.0.2",
          "monty>=2022.9.9",
      ],
      package_data={
          "examples": ["*upf", "UPF", "*poscar"],
          "notebooks_basic": ["*POSCAR", "*poscar", "*eig", "*ipynb"],
          "pseudos": ["*upf", "*UPF"],
          "test-suite": ["Makefile"],
          "test-suite.pseudo": ["*upf", "*UPF"]
      },
      author="EPWpy Development Team",
      license="GNU General Public License",
      url="",
      maintainer="Viet-Anh Ha",
      maintainer_email="haviet.anh52@gmail.com",
)
