# Coleta o volume diario de veiculos nos pedagios da Freeway (BR-290) e da BR-101 em 2024,
# no portal de dados abertos da ANTT (Agencia Nacional de Transportes Terrestres).
# O arquivo da ANTT tem todas as rodovias do Brasil (cerca de 300 MB); o script le linha por linha
# e guarda so as linhas da concessionaria Via Sul (pracas de Gravatai, Santo Antonio da Patrulha
# e Tres Cachoeiras), para nao precisar guardar o arquivo inteiro.
# Rodar a partir da pasta do projeto: python scripts/coleta_antt.py

import requests

ENDERECO = ("https://dados.antt.gov.br/dataset/5bf70ec3-b24e-4f73-99a0-78b200f5e915/resource/"
            "c9f6fa20-b2f9-4bff-9cc2-b24e39f63359/download/volume-trafego-praca-pedagio-2024_diario.csv")
ARQUIVO_SAIDA = "dados/originais/antt_pedagios_viasul_2024.csv"
PRACAS = ["Gravata", "Patrulha", "Cachoeiras"]

resposta = requests.get(ENDERECO, stream=True, timeout=120)
resposta.raise_for_status()
resposta.encoding = "latin-1"

linhas_guardadas = 0
with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
    primeira_linha = True
    for linha in resposta.iter_lines(decode_unicode=True):
        # A primeira linha tem o nome das colunas
        if primeira_linha:
            arquivo.write(linha + "\n")
            primeira_linha = False
            continue
        if "VIA SUL" in linha and any(praca in linha for praca in PRACAS):
            arquivo.write(linha + "\n")
            linhas_guardadas += 1

print("Linhas guardadas:", linhas_guardadas)
