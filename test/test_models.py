import pytest
from pydantic import ValidationError
from models import Categoria, Producto


def test_crear_categoria_valida() -> None:
    cat = Categoria(nombre="  Periféricos  ", descripcion="Accesorios de PC")
    assert cat.id is None
    assert cat.nombre == "Periféricos"
    assert cat.descripcion == "Accesorios de PC"


def test_categoria_nombre_vacio_falla() -> None:
    with pytest.raises(ValidationError):
        Categoria(nombre="   ")


def test_crear_producto_valido() -> None:
    cat = Categoria(id=1, nombre="Componentes")
    prod = Producto(
        nombre="  SSD 1TB  ",
        precio=59.99,
        stock=10,
        categoria=cat,
    )
    assert prod.id is None
    assert prod.nombre == "SSD 1TB"
    assert prod.precio == 59.99
    assert prod.stock == 10
    assert prod.imagen is None


@pytest.mark.parametrize("precio_invalido", [0, -1, -15.50])
def test_producto_precio_invalido_falla(precio_invalido: float) -> None:
    cat = Categoria(id=1, nombre="Componentes")
    with pytest.raises(ValidationError):
        Producto(
            nombre="Placa Base",
            precio=precio_invalido,
            stock=5,
            categoria=cat,
        )


def test_producto_stock_negativo_falla() -> None:
    cat = Categoria(id=1, nombre="Componentes")
    with pytest.raises(ValidationError):
        Producto(
            nombre="Memoria RAM",
            precio=45.0,
            stock=-3,
            categoria=cat,
        )