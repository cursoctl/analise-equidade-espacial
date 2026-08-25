"""
Testes unitários para src/accessibility.py.

Usa geometrias sintéticas simples (quadrados numa grade) para validar que as
métricas de distância e densidade retornam valores esperados, sem depender
de nenhum dado real do IBGE/OSM.
"""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point, box

from src.accessibility import (
    distancia_ao_mais_proximo,
    densidade_no_raio,
    calcular_indice_equidade,
)

CRS_TESTE = "EPSG:31982"  # CRS métrico qualquer, só para os testes rodarem


@pytest.fixture
def setores_sinteticos():
    """3 setores quadrados de 100m, alinhados no eixo X: em 0, 200 e 1000."""
    geometrias = [box(0, 0, 100, 100), box(200, 0, 300, 100), box(1000, 0, 1100, 100)]
    return gpd.GeoDataFrame(
        {"CD_SETOR": ["A", "B", "C"], "renda_media": [3000, 2000, 800]},
        geometry=geometrias,
        crs=CRS_TESTE,
    )


@pytest.fixture
def escola_unica():
    """Uma única escola no centro do setor A (50, 50)."""
    return gpd.GeoDataFrame({"geometry": [Point(50, 50)]}, crs=CRS_TESTE)


def test_distancia_ao_mais_proximo_ordena_corretamente(setores_sinteticos, escola_unica):
    resultado = distancia_ao_mais_proximo(setores_sinteticos, escola_unica)

    dist_a = resultado.loc[resultado["CD_SETOR"] == "A", "dist_equip_m"].iloc[0]
    dist_b = resultado.loc[resultado["CD_SETOR"] == "B", "dist_equip_m"].iloc[0]
    dist_c = resultado.loc[resultado["CD_SETOR"] == "C", "dist_equip_m"].iloc[0]

    # Setor A contém a escola -> menor distância; C é o mais distante
    assert dist_a < dist_b < dist_c


def test_densidade_no_raio_conta_apenas_dentro_do_raio(setores_sinteticos, escola_unica):
    resultado = densidade_no_raio(setores_sinteticos, escola_unica, raio_m=500)

    col = "n_equip_raio_500m"
    assert resultado.loc[resultado["CD_SETOR"] == "A", col].iloc[0] == 1
    # Setor C está a ~950m do centro do setor A -> fora do raio de 500m
    assert resultado.loc[resultado["CD_SETOR"] == "C", col].iloc[0] == 0


def test_calcular_indice_equidade_adiciona_correlacao(setores_sinteticos, escola_unica):
    com_distancia = distancia_ao_mais_proximo(setores_sinteticos, escola_unica)
    resultado = calcular_indice_equidade(com_distancia)

    assert "indice_equidade_z" in resultado.columns
    assert "correlacao_renda_distancia" in resultado.attrs
    # Renda mais alta no setor A (mais perto) -> correlação negativa esperada
    assert resultado.attrs["correlacao_renda_distancia"] < 0
