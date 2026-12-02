from pydantic import BaseModel, Field, field_validator

class Categoria(BaseModel):
    id: int = Field(..., gt=0, description="ID de categoria")
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre de la categoria")
    descripcion: str = Field(default="", description="Descripcion de la categoria")

@field_validator("nombre")
@classmethod
def nombre_no_vacio(cls, v: str) -> str:
    if not v.strip():
        raise ValueError("El nombre no puede estar vacío")
    return v.strip()

def __str__(self) -> str:
    return f"Categoria(id={self.id}, nombre='{self.nombre}', descripcion='{self.descripcion}')"
