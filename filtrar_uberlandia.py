import geopandas as gpd

print("Lendo geopackage completo de MG (pode demorar um pouco)...")
gdf = gpd.read_file("data/raw/MG_setores_CD2022.gpkg")

print(f"Total de setores em MG: {len(gdf)}")
print(f"CRS original: {gdf.crs}")

uberlandia = gdf[gdf["NM_MUN"] == "Uberlândia"].copy()
print(f"Setores em Uberlândia: {len(uberlandia)}")

if len(uberlandia) == 0:
    print("ATENÇÃO: nenhum setor encontrado. Confira o nome exato:")
    print(sorted(gdf["NM_MUN"].unique())[:20], "...")
else:
    uberlandia.to_file("data/raw/setores_censitarios_uberlandia.gpkg", driver="GPKG")
    print("Salvo em data/raw/setores_censitarios_uberlandia.gpkg")
