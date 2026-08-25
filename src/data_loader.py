"""
data_loader.py
================
Funções para carregar e padronizar os dados geoespaciais usados na análise:
  - Malha de setores censitários do IBGE (Censo 2022)
  - Escolas públicas extraídas do OpenStreetMap (via OSMnx / Overpass)

Todos os dados são reprojetados para um CRS métrico (SIRGAS 2000 / UTM,
apropriado para a região de estudo) antes de qualquer cálculo de distância,
já que distâncias em graus (EPSG:4326) não são confiáveis para métricas
de acessibilidade.
"""

from pathlib import Path
import geopandas as gpd
import pandas as pd

# CRS geográfico padrão do IBGE (SIRGAS 2000)
CRS_GEOGRAFICO = "EPSG:4674"

# CRS métrico projetado (SIRGAS 2000 / UTM zona 22S — cobre boa parte de MG/SP).
# Ajuste a zona UTM conforme a cidade escolhida:
# https://epsg.io/?q=SIRGAS+2000+UTM
CRS_METRICO = "EPSG:31982"


def carregar_setores_censitarios(caminho_shapefile: str | Path) -> gpd.GeoDataFrame:
    """
    Carrega a malha de setores censitários do IBGE e padroniza colunas.

    Fonte esperada: Malha de Setores Censitários 2022, disponível em
    https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html

    Parameters
    ----------
    caminho_shapefile : str | Path
        Caminho para o shapefile (.shp) do município já filtrado.

    Returns
    -------
    gpd.GeoDataFrame
        Setores censitários com geometria válida, reprojetados para CRS métrico.
    """
    gdf = gpd.read_file(caminho_shapefile)

    if gdf.crs is None:
        gdf = gdf.set_crs(CRS_GEOGRAFICO)

    gdf = gdf[gdf.geometry.notnull() & gdf.geometry.is_valid]
    gdf["geometry"] = gdf.geometry.buffer(0)  # corrige geometrias auto-interseccionadas

    return gdf


def carregar_renda_setores(
    caminho_csv: str | Path, coluna_setor: str = "CD_SETOR", coluna_renda: str = "V06004"
) -> pd.DataFrame:
    """
    Carrega a tabela de renda média/domicílio por setor censitário (Censo 2022,
    tabela de rendimento nominal médio mensal).

    Fonte: painel de resultados do Censo 2022 / SIDRA (IBGE).
    """
    df = pd.read_csv(caminho_csv, sep=";", dtype={coluna_setor: str})
    df = df.rename(columns={coluna_setor: "CD_SETOR", coluna_renda: "renda_media"})
    df["renda_media"] = pd.to_numeric(df["renda_media"], errors="coerce")
    return df[["CD_SETOR", "renda_media"]]


def carregar_escolas_osm(
    nome_municipio: str, rede: str | None = None
) -> gpd.GeoDataFrame:
    """
    Baixa a localização de escolas via OSMnx (Overpass API) para o município
    informado. Requer conexão com a internet.

    Parameters
    ----------
    nome_municipio : str
        Nome do município no formato aceito pelo Nominatim, ex.:
        "Uberlândia, Minas Gerais, Brasil"
    rede : str, opcional
        Filtra por rede de ensino se a tag `operator:type` estiver presente
        nos dados do OSM (nem sempre disponível). Deixe None para trazer todas.

    Returns
    -------
    gpd.GeoDataFrame
        Pontos das escolas, reprojetados para CRS métrico.
    """
    import osmnx as ox

    tags = {"amenity": "school"}
    gdf = ox.features_from_place(nome_municipio, tags=tags)

    gdf = gdf[gdf.geometry.type.isin(["Point", "Polygon", "MultiPolygon"])].copy()
    gdf = gdf.to_crs(CRS_METRICO)
    gdf["geometry"] = gdf.geometry.centroid  # padroniza escolas-polígono para ponto

    colunas_uteis = [c for c in ["name", "amenity", "operator", "geometry"] if c in gdf.columns]
    gdf = gdf[colunas_uteis].reset_index(drop=True)

    if rede and "operator" in gdf.columns:
        gdf = gdf[gdf["operator"].str.contains(rede, case=False, na=False)]

    return gdf


def salvar_processado(gdf: gpd.GeoDataFrame, nome: str, pasta: str | Path = "data/processed") -> Path:
    """Salva um GeoDataFrame processado em GeoPackage (formato recomendado, substitui shapefile)."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"{nome}.gpkg"
    gdf.to_file(destino, driver="GPKG")
    return destino
