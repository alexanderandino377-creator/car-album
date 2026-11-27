import os
from typing import Optional

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Falta DATABASE_URL en el archivo .env")


def conectar():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


app = FastAPI(title="API de Coches")


class Coche(BaseModel):
    marca: str
    modelo: str
    anio: int
    color: Optional[str] = None
    precio: Optional[float] = None
    combustible: Optional[str] = None


@app.get("/")
def inicio():
    return {"mensaje": "API de coches con FastAPI y Supabase"}


@app.get("/coches")
def listar():
    with conectar() as conn:
        return conn.execute("SELECT * FROM coches ORDER BY id").fetchall()


@app.get("/coches/{id}")
def buscar(id: int):
    with conectar() as conn:
        coche = conn.execute(
            "SELECT * FROM coches WHERE id = %s", (id,)
        ).fetchone()
    if coche is None:
        raise HTTPException(status_code=404, detail="Ese coche no existe")
    return coche


@app.post("/coches", status_code=201)
def agregar(coche: Coche):
    with conectar() as conn:
        return conn.execute(
            """
            INSERT INTO coches (marca, modelo, anio, color, precio, combustible)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
            """,
            (
                coche.marca,
                coche.modelo,
                coche.anio,
                coche.color,
                coche.precio,
                coche.combustible,
            ),
        ).fetchone()


@app.put("/coches/{id}")
def editar(id: int, datos: Coche):
    with conectar() as conn:
        coche = conn.execute(
            """
            UPDATE coches
            SET marca = %s, modelo = %s, anio = %s, color = %s, precio = %s, combustible = %s
            WHERE id = %s
            RETURNING *
            """,
            (
                datos.marca,
                datos.modelo,
                datos.anio,
                datos.color,
                datos.precio,
                datos.combustible,
                id,
            ),
        ).fetchone()
    if coche is None:
        raise HTTPException(status_code=404, detail="Ese coche no existe")
    return coche


@app.delete("/coches/{id}")
def borrar(id: int):
    with conectar() as conn:
        borrado = conn.execute(
            "DELETE FROM coches WHERE id = %s RETURNING id", (id,)
        ).fetchone()
    if borrado is None:
        raise HTTPException(status_code=404, detail="Ese coche no existe")
    return {"mensaje": "Coche borrado"}