# Coleta os estabelecimentos de saude de Porto Alegre no CNES
# (Cadastro Nacional de Estabelecimentos de Saude, Ministerio da Saude), pela API de dados abertos.
# Guarda os dados como vieram em dados/originais/cnes_porto_alegre.json
# Rodar a partir da pasta do projeto: python scripts/coleta_cnes.py

import json
import time

import requests

ENDERECO_API = "https://apidadosabertos.saude.gov.br/cnes/estabelecimentos"
CODIGO_PORTO_ALEGRE = 431490
ARQUIVO_SAIDA = "dados/originais/cnes_porto_alegre.json"

# Tipos de unidade do CNES usados no dashboard
TIPOS_UNIDADE = {
    2: "Centro de saúde / Unidade básica",
    5: "Hospital geral",
    7: "Hospital especializado",
    36: "Clínica / Centro de especialidade",
}

estabelecimentos = []
for codigo_tipo in TIPOS_UNIDADE:
    pagina = 0
    while True:
        # A API devolve no maximo 20 estabelecimentos por pedido
        parametros = {
            "codigo_municipio": CODIGO_PORTO_ALEGRE,
            "codigo_tipo_unidade": codigo_tipo,
            "limit": 20,
            "offset": pagina * 20,
        }
        resposta = requests.get(ENDERECO_API, params=parametros, timeout=60)
        resposta.raise_for_status()
        lote = resposta.json()["estabelecimentos"]
        estabelecimentos += lote
        if len(lote) < 20:
            break
        pagina += 1
        # Pausa curta entre pedidos, para nao sobrecarregar o servidor
        time.sleep(0.3)
    print(TIPOS_UNIDADE[codigo_tipo], "- total ate agora:", len(estabelecimentos))

with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:
    json.dump(estabelecimentos, arquivo, ensure_ascii=False, indent=1)

print("Estabelecimentos salvos:", len(estabelecimentos))
