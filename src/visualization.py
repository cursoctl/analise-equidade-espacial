"""
visualization.py
=================
Funções de plotagem para os mapas do relatório final.
Centraliza estilo (cores, legendas, fonte) para manter consistência visual
entre todas as figuras do projeto.
"""

import matplotlib.pyplot as plt
import geopandas as gpd

PALETA_DISTANCIA = "RdYlGn_r"   # vermelho = longe, verde = perto
PALETA_RENDA = "viridis"


def mapa_coropletico(
    gdf: gpd.GeoDataFrame,
    coluna: str,
    titulo: str,
    legenda: str,
    cmap: str = PALETA_DISTANCIA,
    equipamentos: gpd.GeoDataFrame | None = None,
    caminho_saida: str | None = None,
):
    """
    Gera um mapa coroplético de `coluna` sobre os setores censitários,
    opcionalmente sobrepondo os pontos de equipamentos públicos.
    """
    fig, ax = plt.subplots(figsize=(10, 10))

    gdf.plot(
        column=coluna,
        cmap=cmap,
        linewidth=0.15,
        edgecolor="#404040",
        legend=True,
        legend_kwds={"label": legenda, "shrink": 0.6},
        ax=ax,
        missing_kwds={"color": "#d9d9d9", "label": "Sem dado"},
    )

    if equipamentos is not None:
        equipamentos.plot(ax=ax, color="black", markersize=12, marker="^", label="Escolas")
        ax.legend(loc="lower right", frameon=True)

    ax.set_title(titulo, fontsize=14, fontweight="bold")
    ax.set_axis_off()
    fig.tight_layout()

    if caminho_saida:
        fig.savefig(caminho_saida, dpi=200, bbox_inches="tight")

    return fig, ax


def grafico_dispersao_renda_distancia(
    gdf: gpd.GeoDataFrame,
    coluna_renda: str = "renda_media",
    coluna_distancia: str = "dist_equip_m",
    caminho_saida: str | None = None,
):
    """Dispersão renda x distância, com linha de tendência, para visualizar a correlação."""
    import numpy as np

    fig, ax = plt.subplots(figsize=(8, 6))
    dados = gdf[[coluna_renda, coluna_distancia]].dropna()

    ax.scatter(dados[coluna_renda], dados[coluna_distancia], alpha=0.5, s=18, color="#0369a1")

    if len(dados) > 1:
        coef = np.polyfit(dados[coluna_renda], dados[coluna_distancia], 1)
        x_linha = np.linspace(dados[coluna_renda].min(), dados[coluna_renda].max(), 100)
        ax.plot(x_linha, coef[0] * x_linha + coef[1], color="#dc2626", linewidth=2, label="Tendência")
        ax.legend()

    ax.set_xlabel("Renda média do setor (R$)")
    ax.set_ylabel("Distância à escola mais próxima (m)")
    ax.set_title("Renda x Acessibilidade à Educação")
    fig.tight_layout()

    if caminho_saida:
        fig.savefig(caminho_saida, dpi=200, bbox_inches="tight")

    return fig, ax
