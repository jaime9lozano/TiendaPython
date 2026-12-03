from typing import Optional
from models.categoria import Categoria

class CategoriaRepository:
    def __init__(self) -> None:
        self._categorias: dict[int, Categoria] = {}
        self._siguiente_id: int = 1

    def agregar(self, categoria: Categoria) -> Categoria:
        if any(c.nombre.lower() == categoria.nombre.lower() for c in self._categorias.values()):
            raise ValueError(f"Ya existe una categoría con el nombre '{categoria.nombre}'.")

        if categoria.id is None:
            categoria.id = self._siguiente_id
            self._siguiente_id += 1
        else:
            if categoria.id in self._categorias:
                raise ValueError(f"Ya existe una categoría con el ID {categoria.id}.")
            if categoria.id >= self._siguiente_id:
                self._siguiente_id = categoria.id + 1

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