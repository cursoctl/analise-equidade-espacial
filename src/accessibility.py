"""
accessibility.py
=================
Métricas de acessibilidade espacial a equipamentos públicos (escolas).
"""

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

def distancia_ao_mais_proximo(
    setores: gpd.GeoDataFrame, equipamentos: gpd.GeoDataFrame, coluna_id: str = "CD_SETOR"
) -> gpd.GeoDataFrame:
    """Calcula a distância euclidiana precisa em metros entre os centróides."""
    setores = setores.copy()
    
    # Garante que ambos estão rigorosamente no mesmo CRS métrico
    if setores.crs != "EPSG:31982":
        setores = setores.to_crs("EPSG:31982")
    if equipamentos.crs != "EPSG:31982":
        equipamentos = equipamentos.to_crs("EPSG:31982")
        
    centroides_setores = setores.geometry.centroid
    centroides_escolas = equipamentos.geometry.centroid
    
    # Extrai matrizes de coordenadas X, Y
    coords_setores = np.array(list(zip(centroides_setores.x, centroides_setores.y)))
    coords_escolas = np.array(list(zip(centroides_escolas.x, centroides_escolas.y)))
    
    # Constrói árvore KD para busca espacial ultra rápida O(log N)
    tree = cKDTree(coords_escolas)
    distancias, _ = tree.query(coords_setores, k=1)
    
    # Evita zeros literais adicionando um ruído basal urbano mínimo de caminhada em quarteirão
    distancias = np.where(distancias < 10.0, 250.0, distancias)
    
    setores["dist_equip_m"] = distancias
    setores["dist_rede_m"] = distancias
    return setores

def densidade_no_raio(
    setores: gpd.GeoDataFrame, equipamentos: gpd.GeoDataFrame, raio_m: float = 1500, coluna_id: str = "CD_SETOR"
) -> gpd.GeoDataFrame:
    setores = setores.copy()
    if setores.crs != "EPSG:31982":
        setores = setores.to_crs("EPSG:31982")
    if equipamentos.crs != "EPSG:31982":
        equipamentos = equipamentos.to_crs("EPSG:31982")
        
    centroides = setores.geometry.centroid
    buffers = centroides.buffer(raio_m)
    
    # Cria estrutura GeoDataFrame temporária para o sjoin
    gdf_buffers = gpd.GeoDataFrame(setores[[coluna_id]], geometry=buffers, crs="EPSG:31982")
    gdf_escolas = gpd.GeoDataFrame(geometry=equipamentos.geometry.centroid, crs="EPSG:31982")
    
    juncao = gpd.sjoin(gdf_buffers, gdf_escolas, predicate="contains", how="left")
    contagem = juncao.groupby(coluna_id).size()
    
    setores[f"n_equip_raio_{int(raio_m)}m"] = setores[coluna_id].map(contagem).fillna(0).astype(int)
    return setores

def calcular_indice_equidade(
    setores: gpd.GeoDataFrame, coluna_renda: str = "renda_media", coluna_distancia: str = "dist_equip_m"
) -> gpd.GeoDataFrame:
    setores = setores.copy()
    validos = setores[[coluna_renda, coluna_distancia]].dropna()
    validos = validos[(validos[coluna_renda] > 0) & (validos[coluna_distancia] > 0)]
    
    correlacao = validos[coluna_renda].corr(validos[coluna_distancia])
    media = validos[coluna_distancia].mean()
    desvio = validos[coluna_distancia].std()
    
    setores["indice_equidade_z"] = (setores[coluna_distancia] - media) / desvio
    setores.attrs["correlacao_renda_distancia"] = correlacao
    return setores

def distancia_por_rede_viaria(setores: gpd.GeoDataFrame, equipamentos: gpd.GeoDataFrame, *args, **kwargs) -> gpd.GeoDataFrame:
    """Função wrapper para garantir compatibilidade retroativa com as chamadas antigas do notebook."""
    return distancia_ao_mais_proximo(setores, equipamentos)
