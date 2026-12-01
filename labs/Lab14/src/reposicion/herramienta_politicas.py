"""Herramienta que consulta las políticas internas (la escribe el equipo)."""

from typing import Annotated

from pydantic import Field

from src.reposicion.config import get_settings
from src.reposicion.contratos import (
    ErrorHerramienta,
    RespuestaPoliticas,
    ResultadoConsulta,
)
from src.reposicion.herramientas import herramienta_tipada
from src.reposicion.rag import consultar_politicas, contar_fragmentos
from src.reposicion.servicios import obtener_coleccion

# Su código aquí: agreguen a `Field` el largo mínimo (3) y máximo (200).
Consulta = Annotated[
    str,
    Field(
        min_length=3,
        max_length=200,
        description="Texto de la consulta.",
    ),
]


@herramienta_tipada  # Ya viene decorada: no la quiten.
def buscar_politicas(
    consultas: Annotated[list[Consulta], Field(min_length=1, max_length=5)],
) -> RespuestaPoliticas | ErrorHerramienta:
    # Su código aquí: reescriban este docstring. Es lo que el modelo lee para
    # decidir cuándo usar la herramienta y con qué argumentos.
    """Busca políticas de reposición cuando el usuario pregunta por
    cobertura mínima, conservación o condiciones de almacenamiento.

    Acepta entre 1 y 5 consultas por llamada. Por ejemplo:
    ["cobertura mínima de la merluza", "conservación del tomate"].

    Devuelve los fragmentos relevantes para cada consulta.
    Si alguna consulta no encuentra políticas relevantes, lo indica
    en el mensaje. No se deben inventar reglas.
    """

    coleccion = obtener_coleccion()

    if contar_fragmentos(coleccion) == 0:
        return ErrorHerramienta(
            tipo="sin_resultados",
            mensaje="La base de políticas está vacía: hay que ingerir los documentos.",
        )

    settings = get_settings()

    resultados = [
        ResultadoConsulta(
            consulta=consulta,
            fragmentos=consultar_politicas(
                coleccion=coleccion,
                consulta=consulta,
                distancia_maxima=settings.distancia_maxima,
            ),
        )
        for consulta in consultas
    ]

    sin_resultados = [
        resultado.consulta
        for resultado in resultados
        if not resultado.fragmentos
    ]

    if sin_resultados:
        mensaje = (
            "Sin política relevante para: "
            + "; ".join(sin_resultados)
            + " No inventen una regla."
        )
    else:
        mensaje = "Todas las consultas encontraron políticas."

    return RespuestaPoliticas(
        resultados=resultados,
        mensaje=mensaje,
    )
