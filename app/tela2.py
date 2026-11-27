# Tela 2: saude na enchente
# Se o Guaiba chegar a um nivel, quais servicos de saude ficam em bairros alagados?
# Usa: CNES (servicos de saude), simulacao do INCT (bairros alagados) e mapa oficial dos bairros (ObservaPOA)

import json
import math

import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

PRETO = "#000000"
CINZA_CARTAO = "#2A2A2A"
ROXO = "#8445CC"
LARANJA = "#FF7533"
BRANCO = "#F2F2F2"
CINZA_TEXTO = "#B0B0B0"
CINZA_GRADE = "#3A3A3A"
RECORDE_2024 = 5.35
DATA_CNES = "27/11/2026"

# Uma cor para cada tipo de servico
CORES_SERVICOS = {
    "Hemodiálise": "#FF6FB5",
    "Oncologia": "#FFD34D",
    "Hospital": "#5AA9FF",
    "Unidade básica de saúde": "#3DDBB0",
    "Central de remédios": LARANJA,
}
CATEGORIAS = ["Hemodiálise", "Oncologia", "Hospital", "Unidade básica de saúde"]

# Carrega os dados
with open("dados/processados/inct_limpo.json", encoding="utf-8") as arquivo:
    df = pd.DataFrame(json.load(arquivo))
df["nivel"] = df["nivel"].round(1)

with open("dados/processados/bairros_poa.geojson", encoding="utf-8") as arquivo:
    mapa_bairros = json.load(arquivo)

with open("dados/processados/saude_poa.json", encoding="utf-8") as arquivo:
    servicos = pd.DataFrame(json.load(arquivo))


def centro_do_bairro(nome_bairro):
    # Media dos pontos do maior contorno do bairro (um centro aproximado)
    for bairro in mapa_bairros["features"]:
        if bairro["properties"]["bairro"] == nome_bairro:
            maior = max(bairro["geometry"]["coordinates"], key=lambda poligono: len(poligono[0]))[0]
            longitude = sum(ponto[0] for ponto in maior) / len(maior)
            latitude = sum(ponto[1] for ponto in maior) / len(maior)
            return longitude, latitude
    return None


# Central de abastecimento farmaceutico: segundo a coordenacao do INCT, fica no bairro Praia de Belas.
# O endereco exato nao foi encontrado em base publica; o ponto fica no centro do bairro.
longitude_central, latitude_central = centro_do_bairro("Praia de Belas")
dados_praia_de_belas = df[df["bairro"] == "Praia de Belas"]
nivel_central_comeca = dados_praia_de_belas[dados_praia_de_belas["affected_buildings"] > 0]["nivel"].min()

# Centro de cada bairro, usado na busca por atendimento mais perto
centros_bairros = {}
for nome in df[df["nivel"] == 3.0]["bairro"]:
    centros_bairros[nome] = centro_do_bairro(nome)


def distancia_km(longitude1, latitude1, longitude2, latitude2):
    # Distancia aproximada em linha reta (1 grau de latitude tem cerca de 111 km)
    distancia_x = (longitude1 - longitude2) * 111 * math.cos(math.radians(latitude1))
    distancia_y = (latitude1 - latitude2) * 111
    return math.sqrt(distancia_x ** 2 + distancia_y ** 2)


def formatar_decimal(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",")


def aplicar_estilo(figura, altura):
    figura.update_layout(
        height=altura, margin=dict(l=8, r=24, t=8, b=8),
        paper_bgcolor=CINZA_CARTAO, plot_bgcolor=CINZA_CARTAO,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=11, color=CINZA_TEXTO),
        separators=",.", dragmode=False,
        hoverlabel=dict(bgcolor=PRETO, font_color=BRANCO, bordercolor=ROXO),
    )
    figura.update_xaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    figura.update_yaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    return figura


def bolinha(cor):
    return html.Span(className="bolinha", style={"background": cor})


def cartao_servico(categoria, valor_id, detalhe_id):
    return html.Div(className="cartao indicador indicador-servico", children=[
        html.Span(className="indicador-titulo", children=[bolinha(CORES_SERVICOS[categoria]), categoria]),
        html.Span(id=valor_id, className="indicador-valor"),
        html.Span(id=detalhe_id, className="indicador-detalhe"),
    ])


marcas_regua = {}
for metro in range(3, 11):
    marcas_regua[metro] = {"label": f"{metro} m"}

opcoes_bairros = [{"label": nome, "value": nome} for nome in sorted(centros_bairros)]

layout = html.Div(className="pagina", children=[

    html.Div(className="topo", children=[
        html.Div(className="titulo-tela2", children=[
            html.H1("Saúde na enchente"),
            html.P("Se o Guaíba chegar a este nível, quais serviços de saúde ficam em bairros alagados?",
                   className="pergunta"),
        ]),
        html.Div(className="controle", children=[
            html.Div(className="controle-linha", children=[
                html.Span("Nível do Guaíba", className="controle-titulo"),
                html.Span(id="nivel2-texto", className="controle-valor"),
            ]),
            dcc.Slider(id="nivel2", min=3.0, max=10.0, step=0.1, value=5.3, marks=marcas_regua,
                       updatemode="mouseup"),
            html.Span("Em maio de 2024 o Guaíba chegou a 5,35 m, o maior nível da história.",
                      className="controle-nota"),
        ]),
    ]),

    html.Div(className="grade", children=[

        # Coluna da esquerda: quantos servicos de cada tipo ficam em bairro alagado
        html.Div(className="coluna-indicadores", children=[
            cartao_servico("Hemodiálise", "kpi-rim", "kpi-rim-detalhe"),
            cartao_servico("Oncologia", "kpi-cancer", "kpi-cancer-detalhe"),
            cartao_servico("Hospital", "kpi-hospital", "kpi-hospital-detalhe"),
            cartao_servico("Unidade básica de saúde", "kpi-ubs", "kpi-ubs-detalhe"),
            html.Div(id="cartao-central", className="cartao indicador", children=[
                html.Span(className="indicador-titulo",
                          children=[bolinha(CORES_SERVICOS["Central de remédios"]), "Central de remédios"]),
                html.Span(id="kpi-central", className="indicador-valor"),
                html.Span(id="kpi-central-detalhe", className="indicador-detalhe"),
            ]),
        ]),

        # Coluna do meio: mapa com os servicos
        html.Div(className="cartao cartao-mapa", children=[
            html.H3("Onde ficam os serviços de saúde"),
            html.P("Pontos grandes estão em bairros alagados neste nível. Marque os tipos que quer ver.",
                   className="subtitulo"),
            dcc.Checklist(
                id="tipos-servico", className="filtro-tipos", inline=True,
                options=[{"label": html.Span([bolinha(CORES_SERVICOS[categoria]), categoria]), "value": categoria}
                         for categoria in CATEGORIAS + ["Central de remédios"]],
                value=["Hemodiálise", "Oncologia", "Hospital", "Central de remédios"],
            ),
            html.Div(className="mapa-e-legenda", children=[
                dcc.Graph(id="grafico-mapa2", config={"displayModeBar": False, "scrollZoom": False}),
                html.Div(className="legenda", children=[
                    html.Div(className="legenda-item", children=[
                        html.Span(className="legenda-cor cor-seco"), html.Span("sem água")]),
                    html.Div(className="legenda-item legenda-escala", children=[
                        html.Span("pouco alagado"), html.Span(className="legenda-degrade"),
                        html.Span("100% alagado")]),
                ]),
            ]),
        ]),

        # Coluna da direita: lista dos servicos em bairros alagados
        html.Div(className="cartao", children=[
            html.H3("Serviços em bairros alagados"),
            html.P(id="lista-subtitulo", className="subtitulo"),
            html.Div(id="lista-servicos", className="lista-rolagem"),
        ]),

        # Linha de baixo: curva por tipo de servico
        html.Div(className="cartao cartao-duplo", children=[
            html.H3("Quantos serviços ficam em bairros alagados conforme o rio sobe"),
            html.P("Cada linha é um tipo de serviço. O nível em que a linha começa a subir é o nível de atenção.",
                   className="subtitulo"),
            dcc.Graph(id="grafico-curva2", config={"displayModeBar": False}),
            # O aviso fica embaixo do grafico, no espaco que sobrava no cartao
            html.Div(className="aviso aviso-dentro", children=[
                html.Span("ⓘ Sobre estes números", className="aviso-titulo"),
                html.P("Um serviço aparece como \"em bairro alagado\" quando o bairro onde ele fica tem prédios "
                       "alagados na simulação do INCT. Isso não garante que aquele prédio específico alagou."),
                html.P("O tipo de cada serviço foi identificado pelo nome no CNES (por exemplo, \"nefrologia\", "
                       "\"diálise\", \"oncologia\"). Serviços sem coordenada no CNES ficaram de fora, e 9 serviços "
                       "com coordenada errada foram colocados no centro do bairro informado no próprio CNES."),
                html.P("A localização da central de remédios é aproximada: segundo a coordenação do INCT SiMAI, "
                       "ela fica no bairro Praia de Belas. A relação entre a chuva e a subida do Guaíba não foi "
                       "incluída, porque depende de um modelo hidrológico que não está disponível em base pública."),
            ]),
        ]),

        # Busca por outro atendimento
        html.Div(className="cartao", children=[
            html.H3("Encontre outro atendimento"),
            html.P("Escolha o tipo de atendimento e o bairro onde você mora. Aparecem as 3 unidades mais "
                   "perto da sua casa que ficam em bairros sem água neste nível do rio.", className="subtitulo"),
            html.Div(className="busca-campos", children=[
                html.Label("Tipo de atendimento", className="busca-rotulo"),
                dcc.Dropdown(id="busca-tipo", options=CATEGORIAS, value="Hemodiálise", clearable=False,
                             className="busca-campo"),
                html.Label("Bairro onde você mora", className="busca-rotulo"),
                dcc.Dropdown(id="busca-bairro", options=opcoes_bairros, value="Menino Deus", clearable=False,
                             className="busca-campo"),
            ]),
            html.Div(id="busca-resultado"),
            # A transferencia e feita pela clinica ou pela rede de saude; a lista serve de referencia
            html.P("A transferência de tratamento é solicitada pela sua clínica ou unidade de saúde. Use esta "
                   "lista para saber quais unidades perto de você não foram atingidas e pedir o encaminhamento "
                   "com essa informação.", className="nota-busca"),
            html.P(className="contatos", children=[
                "Precisa de transporte ou ajuda? SAMU ", html.B("192"), " · Defesa Civil ", html.B("199"),
                " · Disque Saúde ", html.B("136"),
            ]),
        ]),
    ]),

    html.P(className="fonte", children=[
        "Fontes: ",
        html.A("CNES, Ministério da Saúde (API de dados abertos)",
               href="https://apidadosabertos.saude.gov.br/cnes/estabelecimentos", target="_blank"),
        f", coletado em {DATA_CNES} · ",
        html.A("INCT SiMAI, simulação de alagamento (data.json)", href="http://vhlab.com.br/INCT/floods/",
               target="_blank"),
        ", baixado em 06/11/2026 · ",
        html.A("Limites oficiais dos bairros, ObservaPOA", href="https://prefeitura.poa.br/smpg/observapoa/mapas",
               target="_blank"),
        ", baixado em 26/11/2026 · Localização da central de remédios: coordenação do INCT SiMAI, "
        "apresentação à turma em 09/11/2026.",
    ]),
])


def servicos_no_nivel(nivel):
    # Marca cada servico como "em bairro alagado" se o bairro ja tem predios alagados neste nivel
    tabela = servicos.copy()
    tabela["alagado"] = tabela["nivel_comeca_alagar"].notna() & (tabela["nivel_comeca_alagar"] <= nivel)
    return tabela


@callback(
    Output("nivel2-texto", "children"),
    Output("kpi-rim", "children"), Output("kpi-rim-detalhe", "children"),
    Output("kpi-cancer", "children"), Output("kpi-cancer-detalhe", "children"),
    Output("kpi-hospital", "children"), Output("kpi-hospital-detalhe", "children"),
    Output("kpi-ubs", "children"), Output("kpi-ubs-detalhe", "children"),
    Output("kpi-central", "children"), Output("kpi-central-detalhe", "children"),
    Output("cartao-central", "className"),
    Output("lista-servicos", "children"), Output("lista-subtitulo", "children"),
    Output("grafico-curva2", "figure"),
    Input("nivel2", "value"),
)
def atualizar_numeros(nivel):
    nivel = round(nivel, 1)
    tabela = servicos_no_nivel(nivel)

    # Cartoes de cada tipo: "X de Y" em bairro alagado
    resultados = []
    for categoria in CATEGORIAS:
        do_tipo = tabela[tabela["categoria"] == categoria]
        alagados = int(do_tipo["alagado"].sum())
        resultados.append(f"{alagados} de {len(do_tipo)}")
        resultados.append("em bairros alagados")

    # Central de remedios: porcentagem do Praia de Belas alagada
    porcentagem_central = dados_praia_de_belas[dados_praia_de_belas["nivel"] == nivel]["percentage"].iloc[0]
    texto_central = formatar_decimal(porcentagem_central, 0) + "%"
    detalhe_central = (f"do bairro Praia de Belas alagado. Começa a alagar com "
                       f"{formatar_decimal(nivel_central_comeca)} m")
    classe_central = "cartao indicador destaque" if porcentagem_central > 0 else "cartao indicador"

    # Lista dos servicos em bairros alagados, do que alaga primeiro ao que alaga por ultimo
    em_risco = tabela[tabela["alagado"]].sort_values(["nivel_comeca_alagar", "categoria", "nome"])
    linhas = []
    for _, servico in em_risco.iterrows():
        linhas.append(html.Div(className="item-lista", children=[
            bolinha(CORES_SERVICOS[servico["categoria"]]),
            html.Div(children=[
                html.Span(servico["nome"], className="item-nome"),
                html.Span(f"{servico['bairro']} · alaga a partir de "
                          f"{formatar_decimal(servico['nivel_comeca_alagar'])} m", className="item-detalhe"),
            ]),
        ]))
    if not linhas:
        linhas = [html.P("Nenhum serviço em bairro alagado neste nível.", className="subtitulo")]
    subtitulo_lista = f"{len(em_risco)} serviços, do que alaga primeiro ao que alaga por último."

    # Curva: para cada nivel, quantos servicos de cada tipo ficam em bairro alagado
    niveis = sorted(df["nivel"].unique())
    figura = go.Figure()
    for categoria in CATEGORIAS:
        do_tipo = servicos[servicos["categoria"] == categoria]
        quantidades = []
        for valor_nivel in niveis:
            quantidades.append(int(((do_tipo["nivel_comeca_alagar"].notna()) &
                                    (do_tipo["nivel_comeca_alagar"] <= valor_nivel)).sum()))
        figura.add_trace(go.Scatter(
            x=niveis, y=quantidades, mode="lines", name=categoria, line=dict(color=CORES_SERVICOS[categoria], width=2.5),
            hovertemplate=categoria + ": %{y} a %{x:.1f} m<extra></extra>",
        ))
    figura.add_vline(x=RECORDE_2024, line=dict(color=LARANJA, dash="dash", width=1.5))
    figura.add_vline(x=nivel, line=dict(color=BRANCO, width=1))
    figura.add_annotation(x=RECORDE_2024, y=1, yref="paper", text="maio de 2024: 5,35 m", showarrow=False,
                          xanchor="left", xshift=6, font=dict(color=LARANJA, size=11))
    aplicar_estilo(figura, 260)
    figura.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, x=0, font=dict(color=BRANCO)))
    figura.update_xaxes(title="nível do Guaíba (m)", dtick=1, ticksuffix=" m")
    figura.update_yaxes(title="serviços em bairro alagado")

    return (formatar_decimal(nivel) + " m", *resultados, texto_central, detalhe_central, classe_central,
            linhas, subtitulo_lista, figura)


@callback(
    Output("grafico-mapa2", "figure"),
    Input("nivel2", "value"), Input("tipos-servico", "value"),
)
def atualizar_mapa(nivel, tipos_escolhidos):
    nivel = round(nivel, 1)
    no_nivel = df[df["nivel"] == nivel]
    tabela = servicos_no_nivel(nivel)

    # Fundo: bairros pintados como na Tela 1
    figura = go.Figure(go.Choroplethmap(
        geojson=mapa_bairros, locations=no_nivel["bairro"], z=no_nivel["percentage"],
        featureidkey="properties.bairro", zmin=0, zmax=100, showscale=False,
        colorscale=[[0, "#6B6B6B"], [0.001, "#6B6B6B"], [0.002, "#E3D2FA"], [0.5, ROXO], [1, "#3D1472"]],
        marker_line_color=PRETO, marker_line_width=0.6, marker_opacity=0.85,
        hovertemplate="<b>%{location}</b><br>%{z:.0f}% dos prédios alagados<extra></extra>",
    ))

    # Pontos: pequenos e apagados em bairro seco; grandes em bairro alagado
    for categoria in CATEGORIAS:
        if categoria not in tipos_escolhidos:
            continue
        do_tipo = tabela[tabela["categoria"] == categoria]
        for alagado, tamanho, opacidade in [(False, 7, 0.55), (True, 13, 1.0)]:
            parte = do_tipo[do_tipo["alagado"] == alagado]
            figura.add_trace(go.Scattermap(
                lat=parte["latitude"], lon=parte["longitude"], mode="markers",
                marker=dict(size=tamanho, color=CORES_SERVICOS[categoria], opacity=opacidade),
                customdata=parte[["nome", "bairro", "endereco"]].values,
                hovertemplate="<b>%{customdata[0]}</b><br>" + categoria +
                              "<br>%{customdata[2]} · %{customdata[1]}<extra></extra>",
                showlegend=False,
            ))

    if "Central de remédios" in tipos_escolhidos:
        figura.add_trace(go.Scattermap(
            lat=[latitude_central], lon=[longitude_central], mode="markers",
            marker=dict(size=18, color=LARANJA),
            hovertemplate="<b>Central de abastecimento farmacêutico</b><br>bairro Praia de Belas "
                          "(localização aproximada)<extra></extra>",
            showlegend=False,
        ))

    figura.update_layout(
        map=dict(style="carto-darkmatter", center=dict(lat=-30.05, lon=-51.19), zoom=10.6),
        uirevision="mapa2",
    )
    aplicar_estilo(figura, 430)
    figura.update_layout(margin=dict(l=0, r=0, t=0, b=0), dragmode="pan", showlegend=False)
    return figura


@callback(
    Output("busca-resultado", "children"),
    Input("busca-tipo", "value"), Input("busca-bairro", "value"), Input("nivel2", "value"),
)
def buscar_atendimento(categoria, bairro, nivel):
    nivel = round(nivel, 1)
    tabela = servicos_no_nivel(nivel)
    longitude_bairro, latitude_bairro = centros_bairros[bairro]

    # Servicos do tipo escolhido que ficam em bairros sem agua neste nivel
    disponiveis = tabela[(tabela["categoria"] == categoria) & (~tabela["alagado"])].copy()
    if len(disponiveis) == 0:
        return html.P("Nenhum serviço deste tipo em bairro sem água neste nível.", className="subtitulo")

    disponiveis["distancia"] = [
        distancia_km(longitude_bairro, latitude_bairro, linha["longitude"], linha["latitude"])
        for _, linha in disponiveis.iterrows()
    ]
    mais_perto = disponiveis.nsmallest(3, "distancia")

    itens = []
    for _, servico in mais_perto.iterrows():
        # Alguns servicos nao tem telefone no CNES; nesse caso o telefone nao aparece
        tem_telefone = pd.notna(servico["telefone"]) and str(servico["telefone"]).strip() != ""
        telefone = f" · tel. {servico['telefone']}" if tem_telefone else ""
        sus = " · atende SUS" if servico["atende_sus"] == "SIM" else ""
        itens.append(html.Div(className="item-lista", children=[
            bolinha(CORES_SERVICOS[categoria]),
            html.Div(children=[
                html.Span(servico["nome"], className="item-nome"),
                html.Span(f"{servico['endereco']}, {servico['bairro']} · cerca de "
                          f"{formatar_decimal(servico['distancia'])} km{telefone}{sus}", className="item-detalhe"),
            ]),
        ]))

    aviso_bairro = []
    no_bairro = df[(df["nivel"] == nivel) & (df["bairro"] == bairro)]["percentage"].iloc[0]
    if no_bairro > 0:
        aviso_bairro = [html.P(f"Atenção: neste nível, {formatar_decimal(no_bairro, 0)}% dos prédios do "
                               f"{bairro} estão alagados na simulação.", className="aviso-bairro")]
    return aviso_bairro + itens
