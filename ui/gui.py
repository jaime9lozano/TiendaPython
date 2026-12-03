import tkinter as tk
from tkinter import messagebox, ttk
from pydantic import ValidationError
from models import Categoria, Producto
from repositories import CategoriaRepository, ProductoRepository


class AppGUI:
    def __init__(
            self,
            categoria_repo: CategoriaRepository,
            producto_repo: ProductoRepository,
    ) -> None:
        self.categoria_repo = categoria_repo
        self.producto_repo = producto_repo

        self.root = tk.Tk()
        self.root.title("Gestión de Catálogo de Productos")
        self.root.geometry("880x560")
        self.root.resizable(True, True)

        self._construir_interfaz()
        self._refrescar_categorias()
        self._refrescar_productos()

    def iniciar(self) -> None:
        self.root.mainloop()

    def _construir_interfaz(self) -> None:
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        tab_productos = ttk.Frame(notebook)
        tab_categorias = ttk.Frame(notebook)

        notebook.add(tab_productos, text="Productos")
        notebook.add(tab_categorias, text="Categorías")

        self._construir_tab_productos(tab_productos)
        self._construir_tab_categorias(tab_categorias)

    # =========================================================
    # PESTAÑA PRODUCTOS
    # =========================================================

    def _construir_tab_productos(self, parent: ttk.Frame) -> None:
        # --- Formulario ---
        form = ttk.LabelFrame(parent, text="Datos del Producto", padding=10)
        form.pack(fill="x", padx=10, pady=5)

        ttk.Label(form, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.ent_prod_nombre = ttk.Entry(form, width=28)
        self.ent_prod_nombre.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(form, text="Precio (€):").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.ent_prod_precio = ttk.Entry(form, width=15)
        self.ent_prod_precio.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(form, text="Stock:").grid(row=0, column=4, sticky="w", padx=5, pady=4)
        self.ent_prod_stock = ttk.Entry(form, width=12)
        self.ent_prod_stock.grid(row=0, column=5, padx=5, pady=4)

        ttk.Label(form, text="Categoría:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.cmb_prod_categoria = ttk.Combobox(form, state="readonly", width=25)
        self.cmb_prod_categoria.grid(row=1, column=1, padx=5, pady=4)

        ttk.Label(form, text="Descripción:").grid(row=1, column=2, sticky="w", padx=5, pady=4)
        self.ent_prod_desc = ttk.Entry(form, width=38)
        self.ent_prod_desc.grid(row=1, column=3, columnspan=3, sticky="we", padx=5, pady=4)

        ttk.Label(form, text="URL Imagen:").grid(row=2, column=0, sticky="w", padx=5, pady=4)
        self.ent_prod_imagen = ttk.Entry(form, width=50)
        self.ent_prod_imagen.grid(row=2, column=1, columnspan=3, sticky="we", padx=5, pady=4)

        # Botones de acción
        btns = ttk.Frame(form)
        btns.grid(row=3, column=0, columnspan=6, pady=(8, 0))

        ttk.Button(btns, text="Alta Producto", command=self._alta_producto).pack(side="left", padx=5)
        ttk.Button(btns, text="Modificar Seleccionado", command=self._modificar_producto).pack(side="left", padx=5)
        ttk.Button(btns, text="Baja Seleccionado", command=self._baja_producto).pack(side="left", padx=5)
        ttk.Button(btns, text="Limpiar Campos", command=self._limpiar_form_producto).pack(side="left", padx=5)

        # --- Filtro por categoría ---
        filtro_frame = ttk.Frame(parent)
        filtro_frame.pack(fill="x", padx=10, pady=(8, 2))

        ttk.Label(filtro_frame, text="Filtrar por categoría:").pack(side="left", padx=(0, 6))
        self.cmb_filtro_cat = ttk.Combobox(filtro_frame, state="readonly", width=28)
        self.cmb_filtro_cat.pack(side="left")
        self.cmb_filtro_cat.bind("<<ComboboxSelected>>", lambda _: self._filtrar_productos())

        # --- Tabla de productos ---
        columnas = ("id", "nombre", "precio", "stock", "categoria", "imagen")
        self.tree_productos = ttk.Treeview(parent, columns=columnas, show="headings", height=12)
        self.tree_productos.heading("id", text="ID")
        self.tree_productos.heading("nombre", text="Nombre")
        self.tree_productos.heading("precio", text="Precio")
        self.tree_productos.heading("stock", text="Stock")
        self.tree_productos.heading("categoria", text="Categoría")
        self.tree_productos.heading("imagen", text="Imagen")

        self.tree_productos.column("id", width=45, anchor="center")
        self.tree_productos.column("nombre", width=180)
        self.tree_productos.column("precio", width=90, anchor="e")
        self.tree_productos.column("stock", width=70, anchor="center")
        self.tree_productos.column("categoria", width=140)
        self.tree_productos.column("imagen", width=220)

        self.tree_productos.pack(fill="both", expand=True, padx=10, pady=8)
        self.tree_productos.bind("<<TreeviewSelect>>", self._al_seleccionar_producto)

    # =========================================================
    # PESTAÑA CATEGORÍAS
    # =========================================================

    def _construir_tab_categorias(self, parent: ttk.Frame) -> None:
        form = ttk.LabelFrame(parent, text="Nueva Categoría", padding=10)
        form.pack(fill="x", padx=10, pady=5)

        ttk.Label(form, text="Nombre:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.ent_cat_nombre = ttk.Entry(form, width=30)
        self.ent_cat_nombre.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(form, text="Descripción:").grid(row=0, column=2, sticky="w", padx=5, pady=4)
        self.ent_cat_desc = ttk.Entry(form, width=40)
        self.ent_cat_desc.grid(row=0, column=3, padx=5, pady=4)

        btns = ttk.Frame(form)
        btns.grid(row=1, column=0, columnspan=4, pady=(8, 0))

        ttk.Button(btns, text="Alta Categoría", command=self._alta_categoria).pack(side="left", padx=5)
        ttk.Button(btns, text="Baja Seleccionada", command=self._baja_categoria).pack(side="left", padx=5)

        columnas = ("id", "nombre", "descripcion")
        self.tree_categorias = ttk.Treeview(parent, columns=columnas, show="headings", height=15)
        self.tree_categorias.heading("id", text="ID")
        self.tree_categorias.heading("nombre", text="Nombre")
        self.tree_categorias.heading("descripcion", text="Descripción")

        self.tree_categorias.column("id", width=60, anchor="center")
        self.tree_categorias.column("nombre", width=220)
        self.tree_categorias.column("descripcion", width=500)

        self.tree_categorias.pack(fill="both", expand=True, padx=10, pady=8)

    # =========================================================
    # LÓGICA Y EVENTOS
    # =========================================================

    def _mostrar_error_pydantic(self, error: ValidationError) -> None:
        mensajes = [f"- {err['loc'][0]}: {err['msg']}" for err in error.errors()]
        messagebox.showerror("Error de validación", "\n".join(mensajes))

    def _refrescar_categorias(self) -> None:
        for item in self.tree_categorias.get_children():
            self.tree_categorias.delete(item)

        categorias = self.categoria_repo.obtener_todas()
        for c in categorias:
            self.tree_categorias.insert("", "end", values=(c.id, c.nombre, c.descripcion))

        opciones = [f"{c.id} - {c.nombre}" for c in categorias]
        self.cmb_prod_categoria["values"] = opciones
        if opciones and not self.cmb_prod_categoria.get():
            self.cmb_prod_categoria.current(0)

        self.cmb_filtro_cat["values"] = ["Todas"] + opciones
        if not self.cmb_filtro_cat.get():
            self.cmb_filtro_cat.current(0)

    def _refrescar_productos(self, productos: list[Producto] | None = None) -> None:
        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)

        lista = productos if productos is not None else self.producto_repo.obtener_todos()
        for p in lista:
            self.tree_productos.insert(
                "",
                "end",
                values=(
                    p.id,
                    p.nombre,
                    f"{p.precio:.2f} €",
                    p.stock,
                    p.categoria.nombre,
                    p.imagen or "Sin imagen",
                ),
            )

    def _filtrar_productos(self) -> None:
        seleccion = self.cmb_filtro_cat.get()
        if not seleccion or seleccion == "Todas":
            self._refrescar_productos()
            return

        cat_id = int(seleccion.split(" - ")[0])
        filtrados = self.producto_repo.buscar_por_categoria(cat_id)
        self._refrescar_productos(filtrados)

    def _al_seleccionar_producto(self, _event: tk.Event) -> None:
        seleccion = self.tree_productos.selection()
        if not seleccion:
            return

        prod_id = int(self.tree_productos.item(seleccion[0], "values")[0])
        prod = self.producto_repo.obtener_por_id(prod_id)
        if not prod:
            return

        self.ent_prod_nombre.delete(0, tk.END)
        self.ent_prod_nombre.insert(0, prod.nombre)

        self.ent_prod_precio.delete(0, tk.END)
        self.ent_prod_precio.insert(0, str(prod.precio))

        self.ent_prod_stock.delete(0, tk.END)
        self.ent_prod_stock.insert(0, str(prod.stock))

        self.ent_prod_desc.delete(0, tk.END)
        self.ent_prod_desc.insert(0, prod.descripcion)

        self.ent_prod_imagen.delete(0, tk.END)
        if prod.imagen:
            self.ent_prod_imagen.insert(0, prod.imagen)

        self.cmb_prod_categoria.set(f"{prod.categoria.id} - {prod.categoria.nombre}")

    def _limpiar_form_producto(self) -> None:
        self.ent_prod_nombre.delete(0, tk.END)
        self.ent_prod_precio.delete(0, tk.END)
        self.ent_prod_stock.delete(0, tk.END)
        self.ent_prod_desc.delete(0, tk.END)
        self.ent_prod_imagen.delete(0, tk.END)
        self.tree_productos.selection_remove(self.tree_productos.selection())

    def _alta_categoria(self) -> None:
        try:
            cat = Categoria(
                nombre=self.ent_cat_nombre.get(),
                descripcion=self.ent_cat_desc.get().strip(),
            )
            self.categoria_repo.agregar(cat)
            self.ent_cat_nombre.delete(0, tk.END)
            self.ent_cat_desc.delete(0, tk.END)
            self._refrescar_categorias()
            messagebox.showinfo("Éxito", f"Categoría '{cat.nombre}' creada con ID {cat.id}.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _baja_categoria(self) -> None:
        seleccion = self.tree_categorias.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona una categoría de la tabla.")
            return

        cat_id = int(self.tree_categorias.item(seleccion[0], "values")[0])
        if self.producto_repo.tiene_productos_en_categoria(cat_id):
            messagebox.showerror("Error", "No se puede eliminar una categoría con productos asociados.")
            return

        try:
            self.categoria_repo.eliminar(cat_id)
            self.cmb_filtro_cat.set("Todas")
            self._refrescar_categorias()
            self._refrescar_productos()
            messagebox.showinfo("Éxito", "Categoría eliminada correctamente.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _obtener_categoria_seleccionada_form(self) -> Categoria | None:
        seleccion = self.cmb_prod_categoria.get()
        if not seleccion:
            messagebox.showwarning("Aviso", "Debes crear y seleccionar una categoría primero.")
            return None
        cat_id = int(seleccion.split(" - ")[0])
        return self.categoria_repo.obtener_por_id(cat_id)

    def _alta_producto(self) -> None:
        categoria = self._obtener_categoria_seleccionada_form()
        if not categoria:
            return

        try:
            precio = float(self.ent_prod_precio.get().strip().replace(",", "."))
            stock = int(self.ent_prod_stock.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Precio y Stock deben ser valores numéricos válidos.")
            return

        imagen = self.ent_prod_imagen.get().strip() or None

        try:
            prod = Producto(
                nombre=self.ent_prod_nombre.get(),
                descripcion=self.ent_prod_desc.get().strip(),
                precio=precio,
                stock=stock,
                categoria=categoria,
                imagen=imagen,
            )
            self.producto_repo.agregar(prod)
            self._limpiar_form_producto()
            self._filtrar_productos()
            messagebox.showinfo("Éxito", f"Producto '{prod.nombre}' añadido con ID {prod.id}.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _modificar_producto(self) -> None:
        seleccion = self.tree_productos.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona primero un producto de la tabla para modificarlo.")
            return

        prod_id = int(self.tree_productos.item(seleccion[0], "values")[0])
        categoria = self._obtener_categoria_seleccionada_form()
        if not categoria:
            return

        try:
            precio = float(self.ent_prod_precio.get().strip().replace(",", "."))
            stock = int(self.ent_prod_stock.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Precio y Stock deben ser valores numéricos válidos.")
            return

        imagen = self.ent_prod_imagen.get().strip() or None

        try:
            actualizado = Producto(
                id=prod_id,
                nombre=self.ent_prod_nombre.get(),
                descripcion=self.ent_prod_desc.get().strip(),
                precio=precio,
                stock=stock,
                categoria=categoria,
                imagen=imagen,
            )
            self.producto_repo.actualizar(actualizado)
            self._limpiar_form_producto()
            self._filtrar_productos()
            messagebox.showinfo("Éxito", f"Producto '{actualizado.nombre}' actualizado.")
        except ValidationError as e:
            self._mostrar_error_pydantic(e)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _baja_producto(self) -> None:
        seleccion = self.tree_productos.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un producto de la tabla para eliminarlo.")
            return

        prod_id = int(self.tree_productos.item(seleccion[0], "values")[0])
        try:
            self.producto_repo.eliminar(prod_id)
            self._limpiar_form_producto()
            self._filtrar_productos()
            messagebox.showinfo("Éxito", "Producto eliminado correctamente.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))