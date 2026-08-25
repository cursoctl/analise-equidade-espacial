"""
gerar_preview_sintetico.py
===========================
ATENÇÃO: este script NÃO faz parte do pipeline de análise real.

Ele existe apenas para gerar uma prévia visual do tipo de mapa que o
projeto produz, usando uma grade de setores fictícios e escolas em
posições aleatórias — sem depender de geopandas/osmnx nem de conexão
com a internet.

Para a análise de verdade, use os módulos em `src/` com dados reais do
IBGE e do OpenStreetMap, conforme descrito em `data/README.md`.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import Normalize
import matplotlib.cm as cm

rng = np.random.default_rng(42)

# --- 1. Grade sintética simulando setores censitários (10x10 células) ---
N = 10
cell_size = 1.0
setores = []
for i in range(N):
    for j in range(N):
        x0, y0 = i * cell_size, j * cell_size
        # Renda média decrescendo do canto superior direito (rico) para o
        # inferior esquerdo (pobre), + ruído — só para ter um padrão espacial plausível
        renda_base = 800 + (i + j) * 220 + rng.normal(0, 250)
        setores.append({"i": i, "j": j, "x0": x0, "y0": y0, "renda_media": max(400, renda_base)})

# --- 2. Escolas sintéticas: mais concentradas na região "rica" ---
n_escolas = 14
escolas_x = rng.normal(loc=7, scale=2.2, size=n_escolas).clip(0, N)
escolas_y = rng.normal(loc=7, scale=2.2, size=n_escolas).clip(0, N)

# --- 3. Distância de cada setor à escola mais próxima ---
for s in setores:
    cx, cy = s["x0"] + cell_size / 2, s["y0"] + cell_size / 2
    dists = np.sqrt((escolas_x - cx) ** 2 + (escolas_y - cy) ** 2)
    s["dist_km"] = dists.min() * 0.9  # fator de escala p/ km fictícios

rendas = np.array([s["renda_media"] for s in setores])
distancias = np.array([s["dist_km"] for s in setores])
correlacao = np.corrcoef(rendas, distancias)[0, 1]

# =========================================================
# Figura 1: mapa coroplético (distância à escola mais próxima)
# =========================================================
fig, ax = plt.subplots(figsize=(8, 8))
norm = Normalize(vmin=distancias.min(), vmax=distancias.max())
cmap = plt.get_cmap("RdYlGn_r")

for s in setores:
    cor = cmap(norm(s["dist_km"]))
    ax.add_patch(
        patches.Rectangle((s["x0"], s["y0"]), cell_size, cell_size,
                           facecolor=cor, edgecolor="#3a3a3a", linewidth=0.4)
    )

ax.scatter(escolas_x, escolas_y, marker="^", color="black", s=60, label="Escolas", zorder=5)
ax.set_xlim(0, N)
ax.set_ylim(0, N)
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("Distância à escola mais próxima por setor (dado SINTÉTICO)", fontsize=12, fontweight="bold")
ax.legend(loc="upper left")

sm = cm.ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])
fig.colorbar(sm, ax=ax, shrink=0.7, label="Distância (km, fictícia)")
fig.tight_layout()
fig.savefig("outputs/preview_mapa_distancia_SINTETICO.png", dpi=180, bbox_inches="tight")

# =========================================================
# Figura 2: dispersão renda x distância
# =========================================================
fig2, ax2 = plt.subplots(figsize=(7, 5.5))
ax2.scatter(rendas, distancias, alpha=0.65, s=40, color="#0369a1")
coef = np.polyfit(rendas, distancias, 1)
x_linha = np.linspace(rendas.min(), rendas.max(), 100)
ax2.plot(x_linha, coef[0] * x_linha + coef[1], color="#dc2626", linewidth=2,
         label=f"Tendência (r = {correlacao:.2f})")
ax2.set_xlabel("Renda média do setor (R$, fictícia)")
ax2.set_ylabel("Distância à escola mais próxima (km, fictícia)")
ax2.set_title("Renda x Acessibilidade à Educação (dado SINTÉTICO)", fontsize=12, fontweight="bold")
ax2.legend()
fig2.tight_layout()
fig2.savefig("outputs/preview_dispersao_SINTETICO.png", dpi=180, bbox_inches="tight")

print(f"Correlação renda x distância (sintética): {correlacao:.3f}")
print("Figuras salvas em outputs/")
