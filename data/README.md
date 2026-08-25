# Fontes de dados

Nenhum dado bruto é versionado neste repositório (ver `.gitignore`) — são
grandes e de fácil reprodução. Baixe-os seguindo os passos abaixo e salve em
`data/raw/`.

## 1. Malha de setores censitários (IBGE)

1. Acesse: https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/15774-malhas.html
2. Vá em **Malhas de Setores Censitários > 2022 > Minas Gerais** (ou o estado
   do seu município)
3. Baixe o shapefile do estado e filtre pelo município de interesse:

```python
import geopandas as gpd
gdf = gpd.read_file("BR_UF_2022.shp")  # ou o setor completo do estado
municipio = gdf[gdf["NM_MUN"] == "Uberlândia"]
municipio.to_file("data/raw/setores_censitarios_uberlandia.shp")
```

## 2. Renda média por setor censitário

1. Painel de resultados do Censo 2022: https://censo2022.ibge.gov.br/panorama/
2. Ou via SIDRA (dados tabulares): https://sidra.ibge.gov.br/
3. Procure pela tabela de **rendimento nominal médio mensal domiciliar per
   capita**, filtrada por setor censitário do município.
4. Exporte como CSV com pelo menos as colunas `CD_SETOR` e a renda média.
5. Salve em `data/raw/renda_setores_uberlandia.csv`.

> Nota: alguns setores censitários têm o dado de renda suprimido pelo IBGE
> por sigilo estatístico (poucos domicílios). Isso é esperado — o pipeline já
> trata esses casos como `NaN`.

## 3. Escolas públicas (OpenStreetMap)

Baixado diretamente pelo notebook via **OSMnx** (não precisa de download manual):

```python
import osmnx as ox
escolas = ox.features_from_place("Uberlândia, Minas Gerais, Brasil", tags={"amenity": "school"})
```

Alternativa manual, caso o OSMnx falhe: [Overpass Turbo](https://overpass-turbo.eu/)
com a query:

```
[out:json];
area["name"="Uberlândia"]["admin_level"="8"]->.a;
node["amenity"="school"](area.a);
out;
```

Exporte como GeoJSON e salve em `data/raw/escolas_uberlandia.geojson`.

## Checklist antes de rodar o notebook

- [ ] `data/raw/setores_censitarios_uberlandia.shp` (+ `.dbf`, `.shx`, `.prj`)
- [ ] `data/raw/renda_setores_uberlandia.csv`
- [ ] Conexão com a internet (para o OSMnx baixar as escolas)
