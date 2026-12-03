from setuptools import find_packages, setup

setup(
    name="catalogo-productos",
    version="1.0.0",
    author="Jaime Lozano",
    description="Aplicación de gestión de catálogo de productos y categorías en Python",
    packages=find_packages(exclude=["tests*", "test*"]),
    python_requires=">=3.10",
    install_requires=[
        "pydantic",
        "tabulate",
    ],
    entry_points={
        "console_scripts": [
            "catalogo-productos=main:main",
        ],
    },
)