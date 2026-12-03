import pytest
from models import Categoria, Producto
from repositories import CategoriaRepository, ProductoRepository


@pytest.fixture
def cat_repo() -> CategoriaRepository:
    return CategoriaRepository()


@pytest.fixture
def prod_repo() -> ProductoRepository:
    return ProductoRepository()


# --- TESTS DE CATEGORÍA REPOSITORY ---

def test_agregar_categoria_autoincrementa_id(cat_repo: CategoriaRepository) -> None:
    c1 = cat_repo.agregar(Categoria(nombre="Periféricos"))
    c2 = cat_repo.agregar(Categoria(nombre="Componentes"))

    assert c1.id == 1
    assert c2.id == 2
    assert len(cat_repo.obtener_todas()) == 2


def test_agregar_categoria_nombre_duplicado_falla(cat_repo: CategoriaRepository) -> None:
    cat_repo.agregar(Categoria(nombre="Monitores"))

    with pytest.raises(ValueError, match="Ya existe una categoría"):
        cat_repo.agregar(Categoria(nombre="monitores"))


def test_eliminar_categoria(cat_repo: CategoriaRepository) -> None:
    cat = cat_repo.agregar(Categoria(nombre="Audio"))
    assert cat.id is not None

    cat_repo.eliminar(cat.id)
    assert cat_repo.obtener_por_id(cat.id) is None

    with pytest.raises(ValueError):
        cat_repo.eliminar(999)


# --- TESTS DE PRODUCTO REPOSITORY ---

def test_crud_completo_producto(
        cat_repo: CategoriaRepository,
        prod_repo: ProductoRepository,
) -> None:
    cat = cat_repo.agregar(Categoria(nombre="Periféricos"))

    # Alta
    p1 = prod_repo.agregar(
        Producto(nombre="Teclado", precio=49.95, stock=10, categoria=cat)
    )
    assert p1.id == 1
    assert prod_repo.obtener_por_id(1) == p1

    # Modificar
    p1_mod = Producto(
        id=p1.id,
        nombre="Teclado Mecánico",
        precio=79.95,
        stock=7,
        categoria=cat,
    )
    prod_repo.actualizar(p1_mod)
    assert prod_repo.obtener_por_id(1).nombre == "Teclado Mecánico"
    assert prod_repo.obtener_por_id(1).precio == 79.95

    # Baja
    prod_repo.eliminar(1)
    assert prod_repo.obtener_por_id(1) is None


def test_buscar_productos_por_categoria(
        cat_repo: CategoriaRepository,
        prod_repo: ProductoRepository,
) -> None:
    cat_perif = cat_repo.agregar(Categoria(nombre="Periféricos"))
    cat_comp = cat_repo.agregar(Categoria(nombre="Componentes"))

    prod_repo.agregar(Producto(nombre="Ratón", precio=20.0, stock=5, categoria=cat_perif))
    prod_repo.agregar(Producto(nombre="Teclado", precio=35.0, stock=4, categoria=cat_perif))
    prod_repo.agregar(Producto(nombre="GPU", precio=399.0, stock=2, categoria=cat_comp))

    assert cat_perif.id is not None
    assert cat_comp.id is not None

    encontrados = prod_repo.buscar_por_categoria(cat_perif.id)
    assert len(encontrados) == 2
    assert all(p.categoria.id == cat_perif.id for p in encontrados)
    assert prod_repo.tiene_productos_en_categoria(cat_comp.id) is True