from typing import Optional
from models.categoria import Categoria

class CategoriaRepository:
    def __init__(self) -> None:
        self._categorias = dict[int, Categoria] = {}

    def agregar (self, categoria: Categoria) -> Categoria:
        if categoria.id in self._categorias:
            raise ValueError(f"Categoria con id {categoria.id} ya existe.")
        if any(c.nombre.lower() == categoria.nombre.lower() for c in self._categorias.values()):
            raise ValueError(f"Categoria con nombre '{categoria.nombre}' ya existe.")
        self._categorias[categoria.id] = categoria
        return categoria

    def obtener_por_id(self, categoria_id: int) -> Optional[Categoria]:
        return self._categorias.get(categoria_id)

    def obtener_todas(self) -> list[Categoria]:
        return list(self._categorias.values())

    def eliminar(self, categoria_id: int) -> None:
        if categoria_id not in self._categorias:
            raise ValueError(f"Categoria con id {categoria_id} no existe.")
        del self._categorias[categoria_id]

    def existe_id(self, categoria_id: int) -> bool:
        return categoria_id in self._categorias