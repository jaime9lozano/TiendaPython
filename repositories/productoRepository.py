from typing import Optional
from models.producto import Producto


class ProductoRepository:
    def __init__(self) -> None:
        self._productos: dict[int, Producto] = {}
        self._siguiente_id: int = 1

    def agregar(self, producto: Producto) -> Producto:
        if producto.id is None:
            producto.id = self._siguiente_id
            self._siguiente_id += 1
        else:
            if producto.id in self._productos:
                raise ValueError(f"Ya existe un producto con el ID {producto.id}.")
            if producto.id >= self._siguiente_id:
                self._siguiente_id = producto.id + 1

        self._productos[producto.id] = producto
        return producto

    def obtener_por_id(self, producto_id: int) -> Optional[Producto]:
        return self._productos.get(producto_id)

    def obtener_todos(self) -> list[Producto]:
        return list(self._productos.values())

    def actualizar(self, producto_actualizado: Producto) -> Producto:
        if producto_actualizado.id not in self._productos:
            raise ValueError(f"No existe ningún producto con el ID {producto_actualizado.id}.")

        self._productos[producto_actualizado.id] = producto_actualizado
        return producto_actualizado

    def eliminar(self, producto_id: int) -> None:
        if producto_id not in self._productos:
            raise ValueError(f"No existe ningún producto con el ID {producto_id}.")

        del self._productos[producto_id]

    def buscar_por_categoria(self, categoria_id: int) -> list[Producto]:
        return [
            prod for prod in self._productos.values()
            if prod.categoria.id == categoria_id
        ]

    def tiene_productos_en_categoria(self, categoria_id: int) -> bool:
        return any(prod.categoria.id == categoria_id for prod in self._productos.values())