# Converte o mapa oficial dos bairros (KML do ObservaPOA) para GeoJSON,
# o formato que o grafico de mapa do Plotly le.
# Tambem troca o nome de cada bairro pelo nome usado no data.json do INCT,
# para que os dois arquivos possam ser juntados.
# Rodar a partir da pasta do projeto: python scripts/converter_bairros.py

import json
import unicodedata
import xml.etree.ElementTree as ET

ARQUIVO_KML = "dados/originais/bairros_poa.kml"
ARQUIVO_INCT = "dados/processados/inct_limpo.json"
ARQUIVO_SAIDA = "dados/processados/bairros_poa.geojson"

KML = "{http://www.opengis.net/kml/2.2}"

# Nomes que nao batem nem depois de tirar acentos e maiusculas
NOMES_DIFERENTES = {
    "CEL. APARICIO BORGES": "Coronel Aparício Borges",
    "PASSO DA AREIA": "Passo D'Areia",
}


def padronizar(nome):
    # Tira acentos, apostrofos e espacos repetidos e deixa tudo em maiusculas
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    sem_acento = sem_acento.replace("'", "").replace("-", " ").upper()
    return " ".join(sem_acento.split())


def ler_pontos(texto_coordenadas):
    # Le os pontos "longitude,latitude" de um contorno e guarda 1 ponto a cada ~20 m,
    # para o mapa ficar leve no navegador
    pontos = []
    for par in texto_coordenadas.split():
        valores = par.split(",")
        ponto = [round(float(valores[0]), 5), round(float(valores[1]), 5)]
        if not pontos:
            pontos.append(ponto)
        elif abs(ponto[0] - pontos[-1][0]) + abs(ponto[1] - pontos[-1][1]) > 0.0002:
            pontos.append(ponto)
    # O contorno precisa terminar no mesmo ponto em que comecou
    if pontos[0] != pontos[-1]:
        pontos.append(pontos[0])
    return pontos


# Nomes dos bairros no data.json do INCT
with open(ARQUIVO_INCT, encoding="utf-8") as arquivo:
    dados_inct = json.load(arquivo)
nomes_inct = {}
for linha in dados_inct:
    nomes_inct[padronizar(linha["bairro"])] = linha["bairro"]

# Le cada bairro do KML
arvore = ET.parse(ARQUIVO_KML)
bairros = {}
for lugar in arvore.iter(KML + "Placemark"):
    nome_kml = lugar.find(".//" + KML + "SimpleData").text
    nome_padrao = padronizar(nome_kml)
    if nome_padrao in NOMES_DIFERENTES:
        nome_inct = NOMES_DIFERENTES[nome_padrao]
    else:
        nome_inct = nomes_inct.get(nome_padrao)
    if nome_inct is None:
        print("Bairro sem correspondencia no INCT:", nome_kml)
        continue

    poligonos = []
    for poligono in lugar.iter(KML + "Polygon"):
        aneis = []
        for anel in poligono.iter(KML + "coordinates"):
            aneis.append(ler_pontos(anel.text))
        poligonos.append(aneis)

    # Alguns bairros (como o Arquipelago) vem divididos em varias partes no KML;
    # as partes de um mesmo bairro sao juntadas em um unico desenho
    if nome_inct in bairros:
        bairros[nome_inct]["geometry"]["coordinates"] += poligonos
    else:
        bairros[nome_inct] = {
            "type": "Feature",
            "id": nome_inct,
            "properties": {"bairro": nome_inct, "nome_prefeitura": nome_kml},
            "geometry": {"type": "MultiPolygon", "coordinates": poligonos},
        }

mapa = {"type": "FeatureCollection", "features": list(bairros.values())}
with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump(mapa, arquivo, ensure_ascii=False)

print("Bairros no mapa:", len(bairros))
print("Bairros no INCT:", len(set(nomes_inct.values())))
