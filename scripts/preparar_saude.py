# Prepara os servicos de saude de Porto Alegre para a Tela 2.
# 1. Le os estabelecimentos do CNES (coletados por scripts/coleta_cnes.py)
# 2. Separa em categorias: rim (dialise), cancer, hospital, unidade basica de saude
# 3. Descobre em qual bairro oficial cada um fica, pelas coordenadas
# 4. Descobre, pela simulacao do INCT, a partir de qual nivel do rio esse bairro comeca a alagar
# Rodar a partir da pasta do projeto: python scripts/preparar_saude.py

import json
import math
import re
import unicodedata

ARQUIVO_CNES = "dados/originais/cnes_porto_alegre.json"
ARQUIVO_BAIRROS = "dados/processados/bairros_poa.geojson"
ARQUIVO_INCT = "dados/processados/inct_limpo.json"
ARQUIVO_SAIDA = "dados/processados/saude_poa.json"

# Palavras no nome que indicam cada especialidade
PALAVRAS_RIM = r"NEFRO|RENAL|DIALIS|HEMODIAL|\bRIM\b|CENTRORIM|VITARIM"
PALAVRAS_CANCER = r"\bONCO|ONCOL|CANCER|RADIOTER|QUIMIOTER"


def descobrir_categoria(estabelecimento):
    nome = (estabelecimento["nome_fantasia"] or "") + " " + (estabelecimento["nome_razao_social"] or "")
    nome = nome.upper()
    tipo = estabelecimento["codigo_tipo_unidade"]
    if re.search(PALAVRAS_RIM, nome):
        return "Hemodiálise"
    if re.search(PALAVRAS_CANCER, nome):
        return "Oncologia"
    if tipo in (5, 7):
        return "Hospital"
    if tipo == 2:
        return "Unidade básica de saúde"
    return None


def ponto_dentro(longitude, latitude, contorno):
    # Teste do raio: conta quantas vezes uma linha horizontal a partir do ponto cruza o contorno.
    # Numero impar de cruzamentos significa que o ponto esta dentro.
    dentro = False
    quantidade = len(contorno)
    for posicao in range(quantidade):
        x1, y1 = contorno[posicao]
        x2, y2 = contorno[(posicao + 1) % quantidade]
        if (y1 > latitude) != (y2 > latitude):
            cruzamento = x1 + (latitude - y1) * (x2 - x1) / (y2 - y1)
            if longitude < cruzamento:
                dentro = not dentro
    return dentro


def achar_bairro(longitude, latitude, mapa):
    for bairro in mapa["features"]:
        for poligono in bairro["geometry"]["coordinates"]:
            if ponto_dentro(longitude, latitude, poligono[0]):
                return bairro["properties"]["bairro"]
    return None


def padronizar(nome):
    # Tira acentos, apostrofos e a palavra "bairro", para comparar nomes de fontes diferentes
    sem_acento = unicodedata.normalize("NFKD", nome or "").encode("ascii", "ignore").decode()
    sem_acento = sem_acento.upper().replace("'", "").replace("-", " ").replace("BAIRRO ", "")
    return " ".join(sem_acento.split())


def centro_do_bairro(bairro):
    # Media dos pontos do maior contorno do bairro (um centro aproximado)
    maior = max(bairro["geometry"]["coordinates"], key=lambda poligono: len(poligono[0]))[0]
    longitude = sum(ponto[0] for ponto in maior) / len(maior)
    latitude = sum(ponto[1] for ponto in maior) / len(maior)
    return longitude, latitude


def distancia_km(longitude1, latitude1, longitude2, latitude2):
    # Distancia aproximada em linha reta (1 grau de latitude tem cerca de 111 km)
    distancia_x = (longitude1 - longitude2) * 111 * math.cos(math.radians(latitude1))
    distancia_y = (latitude1 - latitude2) * 111
    return math.sqrt(distancia_x ** 2 + distancia_y ** 2)


with open(ARQUIVO_CNES, encoding="utf-8") as arquivo:
    estabelecimentos = json.load(arquivo)
with open(ARQUIVO_BAIRROS, encoding="utf-8") as arquivo:
    mapa = json.load(arquivo)
with open(ARQUIVO_INCT, encoding="utf-8") as arquivo:
    dados_inct = json.load(arquivo)

# Para cada bairro: primeiro nivel em que algum predio alaga e primeiro nivel com metade alagada
primeiro_nivel = {}
nivel_metade = {}
for linha in sorted(dados_inct, key=lambda item: item["nivel"]):
    bairro = linha["bairro"]
    if linha["affected_buildings"] > 0 and bairro not in primeiro_nivel:
        primeiro_nivel[bairro] = round(linha["nivel"], 1)
    if linha["percentage"] >= 50 and bairro not in nivel_metade:
        nivel_metade[bairro] = round(linha["nivel"], 1)

# Centro aproximado de cada bairro oficial, procurado pelo nome padronizado
# e todos os pontos da borda de cada bairro
centros_bairros = {}
bordas_bairros = {}
for bairro_mapa in mapa["features"]:
    longitude_centro, latitude_centro = centro_do_bairro(bairro_mapa)
    nome_bairro = bairro_mapa["properties"]["bairro"]
    centros_bairros[padronizar(nome_bairro)] = (nome_bairro, longitude_centro, latitude_centro)
    bordas_bairros[nome_bairro] = []
    for poligono in bairro_mapa["geometry"]["coordinates"]:
        bordas_bairros[nome_bairro] += poligono[0]

servicos = []
sem_coordenada = 0
fora_do_mapa = 0
corrigidos = 0
for estabelecimento in estabelecimentos:
    categoria = descobrir_categoria(estabelecimento)
    if categoria is None:
        continue
    latitude = estabelecimento["latitude_estabelecimento_decimo_grau"]
    longitude = estabelecimento["longitude_estabelecimento_decimo_grau"]
    if latitude is None or longitude is None:
        sem_coordenada += 1
        continue
    bairro = achar_bairro(longitude, latitude, mapa)
    if bairro is None:
        fora_do_mapa += 1
        continue

    # Algumas coordenadas do CNES estao erradas (ex.: Hospital Moinhos de Vento aparece no Centro).
    # Se o ponto fica a mais de 1,5 km da borda do bairro informado pelo proprio CNES,
    # o ponto e movido para o centro desse bairro e marcado como localizacao aproximada.
    localizacao_aproximada = False
    bairro_cnes = centros_bairros.get(padronizar(estabelecimento["bairro_estabelecimento"]))
    if bairro_cnes is not None and bairro_cnes[0] != bairro:
        nome_cnes, longitude_centro, latitude_centro = bairro_cnes
        borda = bordas_bairros[nome_cnes]
        menor_distancia = min(distancia_km(longitude, latitude, ponto[0], ponto[1]) for ponto in borda)
        if menor_distancia > 1.5:
            bairro = nome_cnes
            longitude = longitude_centro
            latitude = latitude_centro
            localizacao_aproximada = True
            corrigidos += 1
    endereco = (estabelecimento["endereco_estabelecimento"] or "").title()
    if estabelecimento["numero_estabelecimento"]:
        endereco += ", " + estabelecimento["numero_estabelecimento"]
    servicos.append({
        "nome": (estabelecimento["nome_fantasia"] or estabelecimento["nome_razao_social"]).title(),
        "categoria": categoria,
        "bairro": bairro,
        "endereco": endereco,
        "telefone": estabelecimento["numero_telefone_estabelecimento"],
        "atende_sus": estabelecimento["estabelecimento_faz_atendimento_ambulatorial_sus"],
        "latitude": latitude,
        "longitude": longitude,
        "nivel_comeca_alagar": primeiro_nivel.get(bairro),
        "nivel_metade_alagada": nivel_metade.get(bairro),
        "codigo_cnes": estabelecimento["codigo_cnes"],
        "localizacao_aproximada": localizacao_aproximada,
    })

with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump(servicos, arquivo, ensure_ascii=False, indent=1)

print("Servicos salvos:", len(servicos))
print("Sem coordenada (descartados):", sem_coordenada)
print("Fora dos limites de Porto Alegre (descartados):", fora_do_mapa)
print("Coordenadas corrigidas para o centro do bairro informado no CNES:", corrigidos)
for categoria in ["Hemodiálise", "Oncologia", "Hospital", "Unidade básica de saúde"]:
    quantidade = len([servico for servico in servicos if servico["categoria"] == categoria])
    print(categoria + ":", quantidade)
