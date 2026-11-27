# Coleta o contorno (malha) das cidades do litoral norte gaucho na API de malhas do IBGE.
# A populacao de cada cidade vem do arquivo do Censo 2022 ja coletado na Fase 2
# (dados/originais/ibge_populacao_rs_2022.json).
# Rodar a partir da pasta do projeto: python scripts/coleta_ibge_litoral.py

import json
import time

import requests

# Codigo IBGE das cidades do litoral escolhidas pela equipe
CIDADES_LITORAL = {
    "4304630": "Capão da Canoa",
    "4323804": "Xangri-lá",
    "4321600": "Tramandaí",
    "4310330": "Imbé",
    "4313508": "Osório",
    "4305454": "Cidreira",
    "4301636": "Balneário Pinhal",
    "4321501": "Torres",
}
ENDERECO = "https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{codigo}"
ARQUIVO_SAIDA = "dados/originais/ibge_malha_litoral.geojson"

cidades = []
for codigo, nome in CIDADES_LITORAL.items():
    parametros = {"formato": "application/vnd.geo+json", "qualidade": "intermediaria"}
    resposta = requests.get(ENDERECO.format(codigo=codigo), params=parametros, timeout=60)
    resposta.raise_for_status()
    contorno = resposta.json()["features"][0]
    contorno["id"] = nome
    contorno["properties"] = {"cidade": nome, "codigo_ibge": codigo}
    cidades.append(contorno)
    print("Baixado:", nome)
    # Pausa curta entre pedidos, para nao sobrecarregar o servidor
    time.sleep(0.3)

with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump({"type": "FeatureCollection", "features": cidades}, arquivo, ensure_ascii=False)

print("Cidades salvas:", len(cidades))

# Estimativa oficial de populacao do IBGE para julho de 2024 (SIDRA, tabela 6579),
# para comparar com o Censo 2022 e ver quanto cada cidade cresceu depois da enchente
codigos = ",".join(CIDADES_LITORAL)
resposta = requests.get(f"https://apisidra.ibge.gov.br/values/t/6579/n6/{codigos}/v/9324/p/2024", timeout=60)
resposta.raise_for_status()
estimativas = []
for linha in resposta.json()[1:]:
    estimativas.append({"codigo_municipio": linha["D1C"], "populacao_2024": int(linha["V"])})
with open("dados/originais/ibge_estimativa_litoral_2024.json", "w", encoding="utf-8") as arquivo:
    json.dump(estimativas, arquivo, ensure_ascii=False, indent=1)
print("Estimativas 2024 salvas:", len(estimativas))
