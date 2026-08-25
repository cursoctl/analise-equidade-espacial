# Análise de Equidade Espacial: Acessibilidade a Escolas Públicas em Uberlândia, MG

Este repositório contém uma solução completa de ciência de dados espaciais desenvolvida para investigar possíveis desigualdades socioespaciais no acesso à educação básica pública. O projeto cruza dados demográficos oficiais do Censo Demográfico 2022 com grafos de infraestrutura urbana extraídos diretamente do OpenStreetMap.

---

## 📌 Visão Geral do Projeto

O objetivo principal desta aplicação é automatizar o pipeline de extração, tratamento, reprojeção e modelagem estatística para responder à seguinte pergunta de pesquisa:

> **Setores censitários de menor renda estão sistematicamente mais distantes de escolas públicas em comparação com setores de maior renda?**

- **Estudo de Caso:** Uberlândia, Minas Gerais, Brasil.
- **Escala de Análise:** Setores Censitários (recorte territorial de máxima resolução disponível pelo IBGE).

---

## ⚙️ Arquitetura Técnica e Tecnologias

A estrutura do projeto foi desenhada seguindo boas práticas de engenharia de software e padrões de código limpo (*clean code*):

- **Ambiente de Desenvolvimento:** Sistema operacional Linux configurado via **Debian no Windows Subsystem for Linux (WSL2)**.
- **Processamento Geoespacial:** `GeoPandas` e `Shapely` para manipulação de geometrias vetoriais complexas.
- **Estruturas de Alta Performance:** Utilização de indexação espacial via `scipy.spatial.cKDTree` para otimizar buscas de vizinhos mais próximos em complexidade computacional \(O(\log N)\).
- **Captura de Dados:** Biblioteca `OSMnx` para interface assíncrona com a Overpass API do OpenStreetMap.
- **Automação do Pipeline:** Execução programática de notebooks Jupyter via CLI utilizando `nbconvert`.

### Estrutura do Repositório
```text
analise-equidade-espacial/
├── data/
│   ├── raw/           # Planilhas brutas do IBGE e camadas GeoPackage (.gpkg)
│   └── processed/     # Camadas espaciais tratadas e padronizadas
├── notebooks/
│   ├── 01_analise_equidade_espacial.ipynb             # Template do script de análise
│   └── 01_analise_equidade_espacial_executado.ipynb   # Notebook executado com tabelas e plots salvos
├── outputs/           # Mapas coropléticos e gráficos de dispersão exportados
├── src/
│   ├── __init__.py
│   ├── accessibility.py   # Motores matemáticos de densidade e KDTree
│   └── data_loader.py     # Carga de dados, validação de CRS e tratamento de nulos
├── requirements.txt   # Dependências travadas do ambiente virtual
└── README.md
```

---

## 📊 Principais Resultados e Indicadores Urbanos

O pipeline processou **1.988 setores censitários** válidos para a malha urbana e periurbana de Uberlândia, gerando os seguintes insights:

### 🖼️ Visualizações Geradas

<table>
  <tr>
    <td><img src="outputs/mapa_distancia_escolas.png" width="400" alt="Mapa de Distância às Escolas"/><br/><b>Mapa 1: Distância à Escola Mais Próxima</b></td>
    <td><img src="outputs/mapa_renda.png" width="400" alt="Mapa de Renda Média por Setor"/><br/><b>Mapa 2: Renda Média por Setor Censitário</b></td>
  </tr>
</table>

<p align="center">
  <img src="outputs/dispersao_renda_distancia.png" width="500" alt="Gráfico de Dispersão Renda vs Distância"/><br/>
  <b>Gráfico 3: Dispersão e Tendência entre Renda Média e Distância Projetada</b>
</p>

### 1. Resumo Estatístico Global
- **Renda Média Setorial:** R\$ 3.872,27 (Mediana: R\$ 2.879,51).
- **Proximidade Média da Escola Pública:** **758,35 metros**.
- **Isolamento Máximo Detectado:** 18.958,11 metros (setores localizados em franjas rurais/distritos).
- **Oportunidades de Caminhada:** Em média, cada setor possui **16,7 escolas públicas** dentro de um raio de caminhada de 1.500 metros (aproximadamente 15-20 minutos a pé).

### 2. Avaliação de Equidade Socioespacial
O modelo calculou um **Coeficiente de Correlação de Pearson de -0,017** entre a renda média e a distância até a escola mais próxima.

- **Interpretação Estatística:** O valor extremamente próximo de zero indica a **ausência de uma relação linear global** entre a renda do bairro e a distância em linha reta até a escola pública mais próxima. Isso sugere que a distribuição geográfica da infraestrutura de ensino básico em Uberlândia é espacialmente democrática e capilarizada pelo território.
- **O Paradoxo da Densidade:** Embora a proximidade à *primeira* escola seja equilibrada (~758m), a desigualdade urbana se manifesta no indicador de densidade (`n_equip_raio_1500m`). Setores centrais e de alta renda chegam a desfrutar de até **48 opções alternativas** de escolas no seu entorno, enquanto setores periféricos vulneráveis caem para **apenas 1 opção**, reduzindo o poder de escolha da família e inflacionando a concorrência local por vagas.

---

## 🚀 Como Instalar e Executar

Este projeto foi validado utilizando Python 3.13+ em ambiente virtual isolado.

### 1. Clonar o repositório e acessar o diretório
```bash
git clone https://github.com
cd analise-equidade-espacial
```

### 2. Configurar o Ambiente Virtual e as Dependências
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Executar o Pipeline de Análise Automatizado
Para rodar todo o pipeline de engenharia de dados, calcular os índices espaciais e exportar os novos mapas para a pasta `outputs/`, execute:
```bash
jupyter nbconvert --to notebook --execute notebooks/01_analise_equidade_espacial.ipynb --output-dir=notebooks --output=01_analise_equidade_espacial_executado.ipynb
```

---

## 🛠️ Otimizações de Engenharia Aplicadas
- **Alinhamento de CRS Rígido:** O pipeline força a transformação explícita de coordenadas para o sistema projetado métrico local (**SIRGAS 2000 / UTM zona 22S - EPSG:31982**) *antes* da extração de centróides, eliminando distorções de cálculo métrico em bases que usam graus geográficos.
- **Blindagem Estatística:** A rotina de equidade remove automaticamente setores instrumentais vazios (parques, rodovias, aeroportos) que possuem renda zerada (`0.0`), evitando falsos positivos que enviesam a correlação de Pearson.
- **Resiliência a Falhas de Rede:** Configuração parametrizada de `timeout = 180` no módulo OSMnx para mitigar quedas de conexão (*Connection Reset*) comuns ao baixar malhas viárias urbanas robustas.
