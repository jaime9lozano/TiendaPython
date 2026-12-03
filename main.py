from models import Categoria, Producto
from repositories import CategoriaRepository, ProductoRepository
from ui import AppGUI, MenuCLI


def cargar_datos_ejemplo(
        cat_repo: CategoriaRepository,
        prod_repo: ProductoRepository,
) -> None:
    cat1 = cat_repo.agregar(Categoria(nombre="Periféricos", descripcion="Teclados, ratones y monitores"))
    cat2 = cat_repo.agregar(Categoria(nombre="Componentes", descripcion="Hardware interno de PC"))

    prod_repo.agregar(
        Producto(
            nombre="Ratón Inalámbrico",
            descripcion="Sensor óptico 2.4GHz",
            precio=24.99,
            stock=12,
            categoria=cat1,
        )
    )
    prod_repo.agregar(
        Producto(
            nombre="SSD NVMe 1TB",
            descripcion="Lectura hasta 3500 MB/s",
            precio=69.90,
            stock=8,
            categoria=cat2,
            imagen="https://ejemplo.com/ssd.png",
        )
    )


def main() -> None:
    categoria_repo = CategoriaRepository()
    producto_repo = ProductoRepository()

    cargar_datos_ejemplo(categoria_repo, producto_repo)

    print("1. Modo Consola (CLI)")
    print("2. Modo Ventana (GUI Tkinter)")
    modo = input("Elige modo de ejecución [1]: ").strip()

    if modo == "2":
        app = AppGUI(categoria_repo, producto_repo)
    else:
        app = MenuCLI(categoria_repo, producto_repo)

    app.iniciar()


if __name__ == "__main__":
    main()