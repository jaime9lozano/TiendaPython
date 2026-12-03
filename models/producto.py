from typing import Optional
from pydantic import BaseModel, Field, field_validator
from models.categoria import Categoria

class Producto(BaseModel):
    id: Optional[int] = Field(default=None, gt=0, description="Identificador único autoincremental")
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre del producto")
    descripcion: str = Field(default="", description="Descripcion del producto")
    precio: float = Field(..., gt=0, description="Precio del producto")
    stock: int = Field(default=0, ge=0, description="Cantidad de stock disponible del producto")
    categoria: Categoria = Field(..., description="Categoría del producto")
    imagen: Optional[str] = Field(default=None, description="URL de la imagen del producto")

    @field_validator("nombre")
    @classmethod
    def nombre_no_vacio(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()

    @field_validator('precio')
    @classmethod
    def validate_precio(cls, value):
        if value < 0:
            raise ValueError("El precio no puede ser negativo")
        return value

    def __str__(self) -> str:
        img_txt = self.imagen if self.imagen else "Sin imagen"
        return (
            f"[{self.id}] {self.nombre} | {self.precio:.2f} € | "
            f"Stock: {self.stock} | Cat: {self.categoria.nombre} | Img: {img_txt}"
        )