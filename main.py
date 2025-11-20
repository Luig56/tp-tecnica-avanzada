"""
README:
T.P. Final, Tecnicas Avanzadas.
En este archivo planteamos la estructura de una versión de menu de un supermercado. Vamos a integrarlo con Sqlite.
declaramos la función principal y luego las funciones secundarias
Luego se agregan las funciones de ingreso y validación de datos
Finalmente se invocammos a la función que crea la tabla productos y la función principal (main)
Profesor: Fabio Lastra. Integrantes, Alicia Palavecino y Luis A. Ruiz
"""


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# ==================================
# 1 CONFIGURACIÓN DE BASE DE DATOS
# ==================================
DATABASE_URL = "sqlite:///./supermercado.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ==================================
# 2 MODELO DE TABLA (SQLAlchemy)
# ==================================
class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    precio = Column(Float, nullable=False)


# Crear la tabla automáticamente si no existe
Base.metadata.create_all(bind=engine)


# ==================================
# 3️ MODELO DE DATOS (Pydantic)
# ==================================
class ProductoSchema(BaseModel):
    nombre: str
    categoria: str
    precio: float

    class Config:
        orm_mode = True


# ==================================
# 4️ INICIALIZAR FASTAPI
# ==================================
app = FastAPI(title="API Supermercado 🛒")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================
# 5️ ENDPOINTS
# ==================================

@app.get("/")
def inicio():
    return {"mensaje": "Bienvenido a la API del Supermercado 🛒"}


@app.get("/productos")
def listar_productos():
    db = SessionLocal()
    productos = db.query(Producto).all()
    db.close()
    return productos


@app.get("/productos/{id}")
def obtener_producto(id: int):
    db = SessionLocal()
    producto = db.query(Producto).filter(Producto.id == id).first()
    db.close()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


@app.post("/productos", status_code=201)
def agregar_producto(prod: ProductoSchema):
    db = SessionLocal()
    nuevo_producto = Producto(
        nombre=prod.nombre,
        categoria=prod.categoria,
        precio=prod.precio
    )
    db.add(nuevo_producto)
    db.commit()
    db.refresh(nuevo_producto)
    db.close()
    return {"mensaje": "Producto agregado correctamente", "producto": nuevo_producto}


@app.put("/productos/{id}")
def actualizar_producto(id: int, prod: ProductoSchema):
    db = SessionLocal()
    producto = db.query(Producto).filter(Producto.id == id).first()
    if not producto:
        db.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    producto.nombre = prod.nombre
    producto.categoria = prod.categoria
    producto.precio = prod.precio
    db.commit()
    db.refresh(producto)
    db.close()
    return {"mensaje": "Producto actualizado correctamente", "producto": producto}


@app.delete("/productos/{id}")
def eliminar_producto(id: int):
    db = SessionLocal()
    producto = db.query(Producto).filter(Producto.id == id).first()
    if not producto:
        db.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    db.delete(producto)
    db.commit()
    db.close()
    return {"mensaje": "Producto eliminado correctamente"}

