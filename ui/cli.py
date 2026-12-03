from pydantic import ValidationError
from tabulate import tabulate
from models import Categoria, Producto
from repositories import CategoriaRepository, ProductoRepository


class MenuCLI:
    def __init__(
            self,
            categoria_repo: CategoriaRepository,
            producto_repo: ProductoRepository,
    ) -> None:
        self.categoria_repo = categoria_repo
        self.producto_repo = producto_repo

    def iniciar(self) -> None:
        while True:
            self._mostrar_menu()
            opcion = input("\nSelecciona una opción: ").strip()

            match opcion:
                case "1":
                    self._alta_producto()
                case "2":
                    self._baja_producto()
                case "3":
                    self._modificar_producto()
                case "4":
                    self._consultar_productos()
                case "5":
                    self._alta_categoria()
                case "6":
                    self._baja_categoria()
                case "7":
                    self._consultar_categorias()
                case "8":
                    self._buscar_productos_por_categoria()
                case "0":
                    print("\nSaliendo de la aplicación. ¡Hasta pronto!")
                    break
                case _:
                    print("\n[Error] Opción no válida. Inténtalo de nuevo.")

    def _mostrar_menu(self) -> None:
        print("\n" + "=" * 45)
        print("   GESTIÓN DE CATÁLOGO DE PRODUCTOS")
        print("=" * 45)
        print("1. Alta de producto")
        print("2. Baja de producto")
        print("3. Modificar producto")
        print("4. Consultar productos")
        print("5. Alta de categoría")
        print("6. Baja de categoría")
        print("7. Consultar categorías")
        print("8. Buscar productos por categoría")
        print("0. Salir")

    # --- HELPERS DE LECTURA SEGURA ---

    def _leer_int(self, mensaje: str) -> int:
        while True:
            valor = input(mensaje).strip()
            try:
                return int(valor)
            except ValueError:
                print("[Error] Debes introducir un número entero válido.")

    def _leer_float(self, mensaje: str) -> float:
        while True:
            valor = input(mensaje).strip().replace(",", ".")
            try:
                return float(valor)
            except ValueError:
                print("[Error] Debes introducir un número decimal válido.")

    def _mostrar_error_pydantic(self, error: ValidationError) -> None:
        print("\n[Error de validación]:")
        for err in error.errors():
            campo = err["loc"][0] if err["loc"] else "campo"
            print(f"  - {campo}: {err['msg']}")

    # --- OPCIONES DE CATEGORÍA ---

    def _alta_categoria(self) -> None:
        print("\n--- ALTA DE CATEGORÍA ---")
        nombre = input("Nombre: ")
        descripcion = input("Descripción (opcional): ").strip()

        try:
            nueva_cat = Categoria(nombre=nombre, descripcion=descripcion)
            self.categoria_repo.agregar(nueva_cat)
            print(f"\n[OK] Categoría '{nueva_cat.nombre}' creada con ID {nueva_cat.id}.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            print(f"\n[Error] {e}")

    def _baja_categoria(self) -> None:
        print("\n--- BAJA DE CATEGORÍA ---")
        if not self.categoria_repo.obtener_todas():
            print("No hay categorías registradas.")
            return

        self._consultar_categorias()
        cat_id = self._leer_int("\nID de la categoría a eliminar: ")

        if self.producto_repo.tiene_productos_en_categoria(cat_id):
            print("\n[Error] No se puede eliminar la categoría porque tiene productos asociados.")
            return

        try:
            self.categoria_repo.eliminar(cat_id)
            print(f"\n[OK] Categoría con ID {cat_id} eliminada.")
        except ValueError as e:
            print(f"\n[Error] {e}")

    def _consultar_categorias(self) -> None:
        print("\n--- LISTADO DE CATEGORÍAS ---")
        categorias = self.categoria_repo.obtener_todas()
        if not categorias:
            print("No hay categorías registradas.")
            return

        filas = [[c.id, c.nombre, c.descripcion] for c in categorias]
        print(tabulate(filas, headers=["ID", "Nombre", "Descripción"], tablefmt="rounded_outline"))

    # --- OPCIONES DE PRODUCTO ---

    def _alta_producto(self) -> None:
        print("\n--- ALTA DE PRODUCTO ---")
        categorias = self.categoria_repo.obtener_todas()
        if not categorias:
            print("[Aviso] Debes crear al menos una categoría antes de dar de alta un producto.")
            return

        nombre = input("Nombre: ")
        descripcion = input("Descripción (opcional): ").strip()
        precio = self._leer_float("Precio (€): ")
        stock = self._leer_int("Stock inicial: ")

        self._consultar_categorias()
        cat_id = self._leer_int("ID de la categoría: ")
        categoria = self.categoria_repo.obtener_por_id(cat_id)
        if not categoria:
            print(f"\n[Error] No existe ninguna categoría con el ID {cat_id}.")
            return

        imagen_input = input("URL de la imagen (Enter para omitir): ").strip()
        imagen = imagen_input if imagen_input else None

        try:
            nuevo_prod = Producto(
                nombre=nombre,
                descripcion=descripcion,
                precio=precio,
                stock=stock,
                categoria=categoria,
                imagen=imagen,
            )
            self.producto_repo.agregar(nuevo_prod)
            print(f"\n[OK] Producto '{nuevo_prod.nombre}' añadido con ID {nuevo_prod.id}.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            print(f"\n[Error] {e}")

    def _baja_producto(self) -> None:
        print("\n--- BAJA DE PRODUCTO ---")
        if not self.producto_repo.obtener_todos():
            print("No hay productos registrados.")
            return

        self._consultar_productos()
        prod_id = self._leer_int("\nID del producto a eliminar: ")

        try:
            self.producto_repo.eliminar(prod_id)
            print(f"\n[OK] Producto con ID {prod_id} eliminado.")
        except ValueError as e:
            print(f"\n[Error] {e}")

    def _modificar_producto(self) -> None:
        print("\n--- MODIFICAR PRODUCTO ---")
        if not self.producto_repo.obtener_todos():
            print("No hay productos registrados.")
            return

        self._consultar_productos()
        prod_id = self._leer_int("\nID del producto a modificar: ")
        actual = self.producto_repo.obtener_por_id(prod_id)
        if not actual:
            print(f"\n[Error] No existe ningún producto con el ID {prod_id}.")
            return

        print("\nDeja el campo en blanco y pulsa Enter para mantener el valor actual:")
        nombre = input(f"Nombre [{actual.nombre}]: ").strip() or actual.nombre

        desc_input = input(f"Descripción [{actual.descripcion}]: ").strip()
        descripcion = desc_input if desc_input != "" else actual.descripcion

        precio_input = input(f"Precio [{actual.precio}]: ").strip().replace(",", ".")
        try:
            precio = float(precio_input) if precio_input else actual.precio
        except ValueError:
            print("[Error] Precio no válido. Modificación cancelada.")
            return

        stock_input = input(f"Stock [{actual.stock}]: ").strip()
        try:
            stock = int(stock_input) if stock_input else actual.stock
        except ValueError:
            print("[Error] Stock no válido. Modificación cancelada.")
            return

        self._consultar_categorias()
        cat_input = input(f"ID Categoría [{actual.categoria.id} - {actual.categoria.nombre}]: ").strip()
        if cat_input:
            try:
                nueva_cat = self.categoria_repo.obtener_por_id(int(cat_input))
                if not nueva_cat:
                    print(f"[Error] No existe categoría con ID {cat_input}. Modificación cancelada.")
                    return
                categoria = nueva_cat
            except ValueError:
                print("[Error] ID de categoría no válido. Modificación cancelada.")
                return
        else:
            categoria = actual.categoria

        img_actual = actual.imagen or "Ninguna"
        img_input = input(f"URL Imagen [{img_actual}] (escribe '-' para quitarla): ").strip()
        if img_input == "-":
            imagen = None
        elif img_input:
            imagen = img_input
        else:
            imagen = actual.imagen

        try:
            actualizado = Producto(
                id=actual.id,
                nombre=nombre,
                descripcion=descripcion,
                precio=precio,
                stock=stock,
                categoria=categoria,
                imagen=imagen,
            )
            self.producto_repo.actualizar(actualizado)
            print(f"\n[OK] Producto '{actualizado.nombre}' actualizado correctamente.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            print(f"\n[Error] {e}")

    def _consultar_productos(self, productos: list[Producto] | None = None) -> None:
        if productos is None:
            print("\n--- LISTADO DE PRODUCTOS ---")
            productos = self.producto_repo.obtener_todos()

        if not productos:
            print("No hay productos para mostrar.")
            return

        filas = [
            [
                p.id,
                p.nombre,
                f"{p.precio:.2f} €",
                p.stock,
                p.categoria.nombre,
                p.imagen or "Sin imagen",
                ]
            for p in productos
        ]
        print(
            tabulate(
                filas,
                headers=["ID", "Nombre", "Precio", "Stock", "Categoría", "Imagen"],
                tablefmt="rounded_outline",
            )
        )

    def _buscar_productos_por_categoria(self) -> None:
        print("\n--- BUSCAR PRODUCTOS POR CATEGORÍA ---")
        if not self.categoria_repo.obtener_todas():
            print("No hay categorías registradas.")
            return

        self._consultar_categorias()
        cat_id = self._leer_int("\nID de la categoría a consultar: ")
        categoria = self.categoria_repo.obtener_por_id(cat_id)
        if not categoria:
            print(f"\n[Error] No existe ninguna categoría con el ID {cat_id}.")
            return

        print(f"\nProductos en la categoría '{categoria.nombre}':")
        encontrados = self.producto_repo.buscar_por_categoria(cat_id)
        self._consultar_productos(encontrados)