# Tela 3: para onde as pessoas vao
# Quando o Guaiba sobe, quantas pessoas saem de Porto Alegre rumo ao litoral norte?
# Usa: ANTT (veiculos por dia nos pedagios da Freeway e da BR-101), reportagens com os numeros
# informados pelas prefeituras do litoral e IBGE (contorno das cidades e estimativa de populacao 2024)

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

PRETO = "#000000"
CINZA_CARTAO = "#2A2A2A"
ROXO = "#8445CC"
ROXO_CLARO = "#C9A6F5"
LARANJA = "#FF7533"
BRANCO = "#F2F2F2"
CINZA_TEXTO = "#B0B0B0"
CINZA_GRADE = "#3A3A3A"
CINZA_SEM_DADO = "#6B6B6B"
DATA_COLETA = "27/11/2026"
LINK_JC = ("https://www.jornaldocomercio.com/cadernos/empresas-e-negocios/2024/06/"
           "1158746-litoral-gaucho-vira-morada-de-quem-nao-quer-voltar-a-cidades-atingidas-pelas-enchentes.html")

# Nome mais claro para cada praca de pedagio
NOMES_PRACAS = {
    "P2-Santo Antônio da Patrulha": "Freeway · Santo Antônio da Patrulha",
    "P3-Gravatai": "Freeway · Gravataí",
    "P1-Três Cachoeiras": "BR-101 · Três Cachoeiras",
}
# O sentido "Decrescente" tem mais veiculos nas sextas (ida para o litoral)
# e o "Crescente" nos domingos (retorno). Isso foi conferido nos dados de marco e abril de 2024.
NOMES_SENTIDOS = {"Decrescente": "Saída", "Crescente": "Retorno"}

# Veiculos de passeio por dia em cada praca e sentido
pedagios = pd.read_csv("dados/originais/antt_pedagios_viasul_2024.csv", sep=";", decimal=",")
pedagios = pedagios[pedagios["tipo_de_veiculo"] == "Passeio"]
pedagios["data"] = pd.to_datetime(pedagios["mes_ano"], dayfirst=True)
pedagios["praca"] = pedagios["praca"].map(NOMES_PRACAS)
pedagios["sentido"] = pedagios["sentido"].map(NOMES_SENTIDOS)
por_dia = pedagios.groupby(["praca", "sentido", "data"])["volume_total"].sum().reset_index()
por_dia["dia_semana"] = por_dia["data"].dt.dayofweek

# Padrao habitual: media de cada dia da semana entre 4 de marco e 25 de abril de 2024, antes das chuvas
antes_das_chuvas = por_dia[(por_dia["data"] >= "2024-03-04") & (por_dia["data"] <= "2024-04-25")]
habitual = antes_das_chuvas.groupby(["praca", "sentido", "dia_semana"])["volume_total"].mean().rename("habitual")
por_dia = por_dia.join(habitual, on=["praca", "sentido", "dia_semana"])
por_dia["acima_do_habitual"] = por_dia["volume_total"] - por_dia["habitual"]

# Cidades do litoral: contorno (IBGE), populacao do Censo 2022, estimativa 2024 e numeros das reportagens
with open("dados/originais/ibge_malha_litoral.geojson", encoding="utf-8") as arquivo:
    mapa_litoral = json.load(arquivo)
with open("dados/originais/ibge_populacao_rs_2022.json", encoding="utf-8") as arquivo:
    populacao_2022 = pd.DataFrame(json.load(arquivo))
with open("dados/originais/ibge_estimativa_litoral_2024.json", encoding="utf-8") as arquivo:
    populacao_2024 = pd.DataFrame(json.load(arquivo))
with open("dados/originais/noticias_litoral.json", encoding="utf-8") as arquivo:
    noticias = pd.DataFrame(json.load(arquivo))

codigos_litoral = {}
for cidade in mapa_litoral["features"]:
    codigos_litoral[cidade["properties"]["codigo_ibge"]] = cidade["properties"]["cidade"]
litoral = populacao_2022[populacao_2022["codigo_municipio"].isin(codigos_litoral)].copy()
litoral["cidade"] = litoral["codigo_municipio"].map(codigos_litoral)
litoral = litoral.merge(populacao_2024, on="codigo_municipio")
litoral["crescimento"] = (litoral["populacao_2024"] / litoral["populacao_2022"] - 1) * 100
litoral = litoral.merge(noticias, on="cidade")


def formatar_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def formatar_data(data):
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
             "outubro", "novembro", "dezembro"]
    return f"{data.day} de {meses[data.month - 1]}"


def aplicar_estilo(figura, altura):
    figura.update_layout(
        height=altura, margin=dict(l=8, r=24, t=8, b=8),
        paper_bgcolor=CINZA_CARTAO, plot_bgcolor=CINZA_CARTAO,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=11, color=CINZA_TEXTO),
        separators=",.", dragmode=False, showlegend=False,
        hoverlabel=dict(bgcolor=PRETO, font_color=BRANCO, bordercolor=ROXO),
    )
    figura.update_xaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    figura.update_yaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    return figura


def indicador(titulo, valor_id, detalhe_id, classe=""):
    return html.Div(className="cartao indicador " + classe, children=[
        html.Span(titulo, className="indicador-titulo"),
        html.Span(id=valor_id, className="indicador-valor"),
        html.Span(id=detalhe_id, className="indicador-detalhe"),
    ])


def item_estrada(cor, nome, descricao):
    return html.Div(className="item-lista", children=[
        html.Span(className="bolinha", style={"background": cor}),
        html.Div([html.Span(nome, className="item-nome"), html.Span(descricao, className="item-detalhe")]),
    ])


# Mapa das cidades: cor pela quantidade de pessoas recebidas (escala logaritmica, porque os numeros
# vao de 600 a 150 mil); cidade sem numero publicado fica cinza
com_numero = litoral[litoral["pessoas"].notna()]
sem_numero = litoral[litoral["pessoas"].isna()]
figura_mapa = go.Figure()
figura_mapa.add_trace(go.Choroplethmap(
    geojson=mapa_litoral, locations=sem_numero["cidade"], z=[0] * len(sem_numero),
    featureidkey="properties.cidade", showscale=False, colorscale=[[0, CINZA_SEM_DADO], [1, CINZA_SEM_DADO]],
    marker_line_color=PRETO, marker_line_width=0.8,
    customdata=sem_numero[["crescimento"]].values,
    hovertemplate="<b>%{location}</b><br>Sem número publicado nas reportagens consultadas"
                  "<br>Moradores fixos: %{customdata[0]:+.1f}% de 2022 para 2024 (IBGE)<extra></extra>",
))
figura_mapa.add_trace(go.Choroplethmap(
    geojson=mapa_litoral, locations=com_numero["cidade"], z=np.log10(com_numero["pessoas"]),
    featureidkey="properties.cidade", showscale=False, zmin=2.5, zmax=5.2,
    colorscale=[[0, "#E3D2FA"], [0.5, ROXO], [1, "#3D1472"]],
    marker_line_color=PRETO, marker_line_width=0.8,
    customdata=com_numero[["pessoas", "o_que_mede", "quem_informou", "data", "crescimento"]].values,
    hovertemplate="<b>%{location}</b><br>%{customdata[0]:,.0f} %{customdata[1]}"
                  "<br>Fonte: %{customdata[2]}, Jornal do Comércio, %{customdata[3]}"
                  "<br>Moradores fixos: %{customdata[4]:+.1f}% de 2022 para 2024 (IBGE)<extra></extra>",
))
figura_mapa.update_layout(map=dict(style="carto-darkmatter", center=dict(lat=-29.8, lon=-50.1), zoom=7.9),
                          uirevision="mapa3")
aplicar_estilo(figura_mapa, 330)
figura_mapa.update_layout(margin=dict(l=0, r=0, t=0, b=0), dragmode="pan")

# Barras das cidades: pessoas recebidas segundo as prefeituras
ordenadas = com_numero.sort_values("pessoas")
cores_barras = [LARANJA if cidade == "Capão da Canoa" else ROXO for cidade in ordenadas["cidade"]]
figura_cidades = go.Figure(go.Bar(
    x=ordenadas["pessoas"], y=ordenadas["cidade"], orientation="h", marker_color=cores_barras,
    text=[formatar_numero(valor) for valor in ordenadas["pessoas"]], textposition="outside",
    textfont=dict(color=BRANCO), cliponaxis=False,
    customdata=ordenadas[["o_que_mede", "quem_informou"]].values,
    hovertemplate="<b>%{y}</b>: %{x:,.0f}<br>%{customdata[0]}<br>Fonte: %{customdata[1]}<extra></extra>",
))
aplicar_estilo(figura_cidades, 260)
figura_cidades.update_layout(margin=dict(l=8, r=60, t=8, b=8))
# Na escala logaritmica, mostra so as marcas de 1 mil, 10 mil e 100 mil, para os numeros nao se sobreporem
figura_cidades.update_xaxes(type="log", title="pessoas (escala logarítmica)",
                            tickvals=[1000, 10000, 100000], ticktext=["1 mil", "10 mil", "100 mil"])
figura_cidades.update_yaxes(tickfont=dict(color=BRANCO))

opcoes_pracas = [{"label": nome, "value": nome} for nome in NOMES_PRACAS.values()]

layout = html.Div(className="pagina", children=[

    html.Div(className="topo", children=[
        html.Div(className="titulo-tela2", children=[
            html.H1("Para onde as pessoas vão"),
            html.P("Quando o Guaíba sobe, quantas pessoas deixam Porto Alegre rumo ao litoral norte?",
                   className="pergunta"),
        ]),
        html.Div(className="controle", children=[
            html.Div(className="controle-linha", children=[html.Span("Praça de pedágio", className="controle-titulo")]),
            dcc.Dropdown(id="praca", options=opcoes_pracas, value="Freeway · Santo Antônio da Patrulha",
                         clearable=False, className="busca-campo"),
            html.Span("Veículos de passeio por dia, de 20 de abril a 20 de maio de 2024 (15 dias antes e 15 dias "
                      "depois do pico do Guaíba).", className="controle-nota", style={"marginTop": "8px"}),
        ]),
    ]),

    html.Div(className="grade", children=[

        html.Div(className="coluna-indicadores", children=[
            indicador("Saldo de veículos rumo ao litoral", "kpi-saldo", "kpi-saldo-detalhe", "destaque"),
            indicador("Maior fluxo de saída", "kpi-pico", "kpi-pico-detalhe"),
            html.Div(className="cartao indicador", children=[
                html.Span("Pessoas no litoral norte no auge", className="indicador-titulo"),
                html.Span("400 a 500 mil", className="indicador-valor"),
                html.Span(["Estimativa da Amlinorte (Associação dos Municípios do Litoral Norte), ",
                           html.A("Jornal do Comércio", href=LINK_JC, target="_blank"), ", 16/06/2024"],
                          className="indicador-detalhe"),
            ]),
            html.Div(className="cartao aviso", children=[
                html.Span("ⓘ Sobre estes números", className="aviso-titulo"),
                html.P("Os pedágios registram veículos, não pessoas. O padrão habitual é a média do mesmo dia da "
                       "semana entre 4 de março e 25 de abril de 2024, antes das chuvas."),
                html.P("Os números por cidade foram informados pelas prefeituras às reportagens e medem coisas "
                       "diferentes (pico de visitantes, atendimentos, novos moradores). Servem para comparar a "
                       "ordem de grandeza, não para somar."),
            ]),
        ]),

        html.Div(className="cartao", children=[
            html.H3("Saldo diário de veículos: saídas menos retornos, acima do padrão habitual"),
            html.P(id="linha-subtitulo", className="subtitulo"),
            dcc.Graph(id="grafico-saldo-diario", config={"displayModeBar": False}),
            # Texto abaixo do grafico: o que os dados mostram e para quem esta tela serve
            html.Div(className="conclusao", children=[
                html.Div(className="conclusao-bloco", children=[
                    html.Span("O que o gráfico mostra", className="conclusao-titulo"),
                    html.P(id="conclusao-texto"),
                ]),
                html.Div(className="conclusao-bloco", children=[
                    html.Span("Para que serve esta tela", className="conclusao-titulo"),
                    html.P("Quando o Guaíba sobe, as cidades do litoral norte recebem muito mais gente do que "
                           "costumam. Esta tela ajuda prefeituras, mercados, distribuidoras e a Defesa Civil a se "
                           "prepararem: reforçar o estoque de água potável e de alimentos e planejar as rotas de "
                           "abastecimento antes que a demanda chegue."),
                ]),
            ]),
        ]),

        html.Div(className="cartao cartao-mapa", children=[
            html.H3("Pessoas recebidas pelas cidades do litoral"),
            html.P("Números informados pelas prefeituras. Passe o mouse sobre a cidade para ver a fonte.",
                   className="subtitulo"),
            html.Div(className="mapa-e-legenda", children=[
                dcc.Graph(figure=figura_mapa, config={"displayModeBar": False, "scrollZoom": False}),
                html.Div(className="legenda", children=[
                    html.Div(className="legenda-item", children=[
                        html.Span(className="legenda-cor cor-seco"), html.Span("sem número publicado")]),
                    html.Div(className="legenda-item legenda-escala", children=[
                        html.Span("menos pessoas"), html.Span(className="legenda-degrade"),
                        html.Span("mais pessoas")]),
                ]),
            ]),
        ]),

        html.Div(className="cartao cartao-duplo", children=[
            html.H3("Pessoas recebidas por cidade, segundo as prefeituras"),
            html.P("Capão da Canoa, em destaque, recebeu entre 150 mil e 180 mil pessoas nos dias mais críticos, "
                   "mais que o dobro dos seus cerca de 64 mil moradores fixos.", className="subtitulo"),
            dcc.Graph(figure=figura_cidades, config={"displayModeBar": False}),
        ]),

        html.Div(className="cartao", children=[
            html.H3("Vias de acesso ao litoral norte"),
            html.P("Por estas vias chegam as pessoas e também o abastecimento das cidades quando a população "
                   "aumenta.", className="subtitulo"),
            item_estrada(LARANJA, "Freeway (BR-290)",
                         "De Porto Alegre a Osório. Pedágios de Gravataí e Santo Antônio da Patrulha."),
            item_estrada(LARANJA, "BR-101", "De Osório a Torres. Pedágio de Três Cachoeiras."),
            item_estrada(ROXO_CLARO, "RS-030 e RS-040", "Alternativas à Freeway, sem pedágio federal."),
            item_estrada(ROXO_CLARO, "RS-389 (Estrada do Mar)",
                         "De Osório a Torres pela orla, passando por Xangri-lá e Capão da Canoa."),
            html.P("Estas informações apoiam o planejamento da Defesa Civil e das prefeituras; não constituem "
                   "recomendação de rota.", className="contatos"),
        ]),
    ]),

    html.P(className="fonte", children=[
        "Fontes: ",
        html.A("ANTT, volume de tráfego por praça de pedágio (2024, diário)",
               href="https://dados.antt.gov.br/dataset/volume-trafego-praca-pedagio", target="_blank"),
        f", coletado em {DATA_COLETA} · ",
        html.A("Jornal do Comércio, 16/06/2024", href=LINK_JC, target="_blank"),
        f", consultado em {DATA_COLETA} · ",
        html.A("IBGE, Censo 2022 (SIDRA 4709)", href="https://sidra.ibge.gov.br/tabela/4709", target="_blank"),
        ", coletado em 09/11/2026 · ",
        html.A("IBGE, estimativas de população 2024 (SIDRA 6579)", href="https://sidra.ibge.gov.br/tabela/6579",
               target="_blank"),
        " e ",
        html.A("malhas municipais", href="https://servicodados.ibge.gov.br/api/docs/malhas?versao=3", target="_blank"),
        f", coletados em {DATA_COLETA}.",
    ]),
])


@callback(
    Output("kpi-saldo", "children"), Output("kpi-saldo-detalhe", "children"),
    Output("kpi-pico", "children"), Output("kpi-pico-detalhe", "children"),
    Output("grafico-saldo-diario", "figure"), Output("linha-subtitulo", "children"),
    Output("conclusao-texto", "children"),
    Input("praca", "value"),
)
def atualizar_tela3(praca):
    # Periodo: 15 dias antes e 15 dias depois do pico do Guaiba (5 de maio de 2024)
    da_praca = por_dia[(por_dia["praca"] == praca) & (por_dia["data"] >= "2024-04-20") &
                       (por_dia["data"] <= "2024-05-20")]
    saida = da_praca[da_praca["sentido"] == "Saída"].set_index("data").sort_index()
    retorno = da_praca[da_praca["sentido"] == "Retorno"].set_index("data").sort_index()

    # Saldo do dia: (saidas acima do habitual) menos (retornos acima do habitual)
    saldo_dia = saida["acima_do_habitual"] - retorno["acima_do_habitual"]
    saldo_maio = int(saldo_dia.loc["2024-05-01":"2024-05-20"].sum())

    # Porcentagem em relacao ao habitual, entre 5 e 8 de maio
    saida_porcentagem = (saida["volume_total"] / saida["habitual"] - 1) * 100
    retorno_porcentagem = (retorno["volume_total"] / retorno["habitual"] - 1) * 100
    saida_janela = saida_porcentagem.loc["2024-05-05":"2024-05-08"]
    retorno_janela = retorno_porcentagem.loc["2024-05-05":"2024-05-08"]
    dia_pico = saida_janela.idxmax()

    # Barras: roxo quando sairam mais veiculos do que retornaram; cinza no contrario; laranja de 5 a 8 de maio
    cores = []
    for data, valor in saldo_dia.items():
        if pd.Timestamp("2024-05-05") <= data <= pd.Timestamp("2024-05-08"):
            cores.append(LARANJA)
        elif valor >= 0:
            cores.append(ROXO)
        else:
            cores.append(CINZA_SEM_DADO)
    figura = go.Figure(go.Bar(
        x=saldo_dia.index, y=saldo_dia.values, marker_color=cores,
        hovertemplate="%{x|%d/%m}: %{y:+,.0f} veículos<extra></extra>",
    ))
    figura.add_hline(y=0, line=dict(color=CINZA_TEXTO, width=1))
    dia_maior_saldo = saldo_dia.idxmax()
    figura.add_annotation(x=dia_maior_saldo, y=saldo_dia.max(), yshift=12, showarrow=False, xanchor="left",
                          text=f"Maior saldo: {formatar_numero(saldo_dia.max())} veículos em "
                               f"{formatar_data(dia_maior_saldo)}",
                          font=dict(color=LARANJA, size=11))
    aplicar_estilo(figura, 330)
    figura.update_yaxes(tickformat=",.0f", title="veículos")
    figura.update_xaxes(dtick=86400000 * 5, tickformat="%d/%m")
    subtitulo = (f"{praca}. Barras acima de zero indicam mais saídas do que retornos em relação ao habitual. "
                 "Em laranja, de 5 a 8 de maio, logo após o pico do Guaíba.")

    # Conclusao com os numeros do pedagio escolhido
    saldo_janela = int(saldo_dia.loc["2024-05-05":"2024-05-08"].sum())
    conclusao = (f"Entre 5 e 8 de maio, logo depois do pico do Guaíba, {formatar_numero(saldo_janela)} veículos a "
                 f"mais seguiram para o litoral do que voltaram, em relação ao habitual. No dia "
                 f"{formatar_data(dia_pico)}, as saídas ficaram {saida_janela.max():.0f}% acima de um dia normal. "
                 "O mesmo movimento aparece nos três pedágios, o que indica uma saída real de pessoas de Porto "
                 "Alegre rumo ao litoral.")

    return (
        formatar_numero(saldo_maio),
        "veículos a mais seguiram para o litoral do que retornaram, de 1 a 20 de maio, em relação ao habitual",
        formatar_data(dia_pico),
        (f"Saídas {saida_janela.max():.0f}% acima do habitual; entre 5 e 8 de maio, os retornos ficaram até "
         f"{abs(retorno_janela.min()):.0f}% abaixo"),
        figura, subtitulo, conclusao,
    )
