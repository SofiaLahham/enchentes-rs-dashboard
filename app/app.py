# Dashboard das enchentes em Porto Alegre
# Tela 1: simulacao do INCT SiMAI (usa apenas o data.json do INCT, depois de limpo)
# Rodar a partir da pasta do projeto: python app/app.py  e abrir http://127.0.0.1:8050

import json
import os
import sys

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

# Os caminhos dos dados (dados/...) partem da pasta principal do projeto.
# Estas linhas garantem isso mesmo quando o dashboard e iniciado de outra pasta (por exemplo, no servidor).
PASTA_APP = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(PASTA_APP))
sys.path.insert(0, PASTA_APP)

# Paleta: fundo preto, cartoes cinza escuro, dados em roxo e destaque em laranja
PRETO = "#000000"
CINZA_CARTAO = "#2A2A2A"
ROXO = "#8445CC"
LARANJA = "#FF7533"
BRANCO = "#F2F2F2"
CINZA_TEXTO = "#B0B0B0"
CINZA_GRADE = "#3A3A3A"
RECORDE_2024 = 5.35

# Datas em que cada arquivo foi baixado (fixas, para nao mudarem quando o projeto for copiado)
DATA_INCT = "06/11/2026"
DATA_BAIRROS = "26/11/2026"


def formatar_numero(valor):
    # Escreve 136373 como "136.373"
    return f"{valor:,.0f}".replace(",", ".")


def formatar_decimal(valor, casas=1):
    # Escreve 5.3 como "5,3"
    return f"{valor:.{casas}f}".replace(".", ",")


# Carrega os dados limpos do INCT (uma linha por nivel e bairro)
with open("dados/processados/inct_limpo.json", encoding="utf-8") as arquivo:
    df = pd.DataFrame(json.load(arquivo))
df["nivel"] = df["nivel"].round(1)

# Carrega o desenho dos bairros (convertido por scripts/converter_bairros.py)
with open("dados/processados/bairros_poa.geojson", encoding="utf-8") as arquivo:
    mapa_bairros = json.load(arquivo)

populacao_cidade = df[df["nivel"] == 3.0]["population"].sum()
total_bairros = df[df["nivel"] == 3.0]["bairro"].count()
pessoas_por_nivel = df.groupby("nivel")["affected_population"].sum()


def aplicar_estilo(figura, altura):
    # Deixa todos os graficos com o mesmo visual escuro
    figura.update_layout(
        height=altura, margin=dict(l=8, r=24, t=8, b=8),
        paper_bgcolor=CINZA_CARTAO, plot_bgcolor=CINZA_CARTAO,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=11, color=CINZA_TEXTO),
        showlegend=False, separators=",.",
        hoverlabel=dict(bgcolor=PRETO, font_color=BRANCO, bordercolor=ROXO),
        dragmode=False,
    )
    # fixedrange desliga o zoom ao clicar e arrastar sobre o grafico
    figura.update_xaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    figura.update_yaxes(gridcolor=CINZA_GRADE, zeroline=False, linecolor=CINZA_GRADE, fixedrange=True)
    return figura


def cartao(titulo, subtitulo_id, conteudo, classe=""):
    return html.Div(className="cartao " + classe, children=[
        html.H3(titulo),
        html.P(id=subtitulo_id, className="subtitulo"),
        conteudo,
    ])


def indicador(titulo, valor_id, detalhe_id, classe=""):
    return html.Div(className="cartao indicador " + classe, children=[
        html.Span(titulo, className="indicador-titulo"),
        html.Span(id=valor_id, className="indicador-valor"),
        html.Span(id=detalhe_id, className="indicador-detalhe"),
    ])


marcas_regua = {}
for metro in range(3, 11):
    marcas_regua[metro] = {"label": f"{metro} m"}

tela1 = html.Div(className="pagina", children=[

    # Topo: titulo e regua do nivel do rio
    html.Div(className="topo", children=[
        html.Div(children=[
            html.H1("Enchentes em Porto Alegre"),
            html.P("Se o Guaíba chegar a este nível, quais bairros e quantas pessoas são afetados?",
                   className="pergunta"),
        ]),
        html.Div(className="controle", children=[
            html.Div(className="controle-linha", children=[
                html.Span("Nível do Guaíba", className="controle-titulo"),
                html.Span(id="nivel-texto", className="controle-valor"),
            ]),
            dcc.Slider(id="nivel", min=3.0, max=10.0, step=0.1, value=5.3, marks=marcas_regua,
                       updatemode="mouseup"),
            html.Span("Em maio de 2024 o Guaíba chegou a 5,35 m, o maior nível da história.",
                      className="controle-nota"),
        ]),
    ]),

    html.Div(className="grade", children=[

        # Coluna da esquerda: indicadores
        html.Div(className="coluna-indicadores", children=[
            indicador("Pessoas afetadas", "kpi-pessoas", "kpi-pessoas-detalhe", "destaque"),
            indicador("Prédios afetados", "kpi-predios", "kpi-predios-detalhe"),
            indicador("Bairros atingidos", "kpi-bairros", "kpi-bairros-detalhe"),
            html.Div(className="cartao aviso", children=[
                html.Span("ⓘ Sobre estes números", className="aviso-titulo"),
                html.P("São estimativas de uma simulação do INCT SiMAI, a partir do arquivo data.json "
                       "fornecido pela professora Katherine."),
                html.P("A simulação considera só a altura do terreno: não considera os prédios nem a água "
                       "que volta pelos bueiros."),
                html.P("A população afetada supõe que as pessoas se distribuem igualmente entre todos "
                       "os prédios do bairro."),
            ]),
        ]),

        # Coluna do meio: mapa
        cartao("Como a água avança pelos bairros", "mapa-subtitulo",
               html.Div(className="mapa-e-legenda", children=[
                   dcc.Graph(id="grafico-mapa", config={"displayModeBar": False, "scrollZoom": False}),
                   # Legenda das cores do mapa
                   html.Div(className="legenda", children=[
                       html.Div(className="legenda-item", children=[
                           html.Span(className="legenda-cor cor-seco"),
                           html.Span("sem água"),
                       ]),
                       html.Div(className="legenda-item legenda-escala", children=[
                           html.Span("pouco alagado"),
                           html.Span(className="legenda-degrade"),
                           html.Span("100% alagado"),
                       ]),
                   ]),
               ]),
               "cartao-mapa"),

        # Coluna da direita: ranking
        cartao("Bairros com mais pessoas afetadas", "ranking-subtitulo",
               dcc.Graph(id="grafico-ranking", config={"displayModeBar": False})),

        # Linha de baixo: curva e porcentagem por bairro
        cartao("Pessoas afetadas conforme o rio sobe", "curva-subtitulo",
               dcc.Graph(id="grafico-curva", config={"displayModeBar": False}), "cartao-largo"),
        cartao("Porcentagem de prédios alagados em cada bairro atingido", "porcentagem-subtitulo",
               html.Div(className="rolagem", children=[
                   dcc.Graph(id="grafico-porcentagem", config={"displayModeBar": False})]),
               "cartao-largo"),
    ]),

    html.P(className="fonte", children=[
        "Fontes: ",
        html.A("INCT SiMAI, simulação de alagamento (data.json)", href="http://vhlab.com.br/INCT/floods/",
               target="_blank"),
        f", baixado em {DATA_INCT}, com prédios do OpenStreetMap e população do Censo IBGE 2022 · ",
        html.A("Limites oficiais dos bairros, ObservaPOA (Prefeitura de Porto Alegre)",
               href="https://prefeitura.poa.br/smpg/observapoa/mapas", target="_blank"),
        f", baixado em {DATA_BAIRROS}.",
    ]),
])

# A Tela 2 fica em outro arquivo (app/tela2.py), com os seus proprios graficos
import tela2
import tela3

# Abas no topo para trocar de tela
app = Dash(__name__, title="Enchentes em Porto Alegre")
# "server" e usado pelo gunicorn para publicar o dashboard na internet
server = app.server
app.layout = html.Div(children=[
    dcc.Tabs(className="abas", value="tela1", children=[
        dcc.Tab(label="Tela 1 · Simulação do INCT", value="tela1", children=tela1,
                className="aba", selected_className="aba-ativa"),
        dcc.Tab(label="Tela 2 · Saúde", value="tela2", children=tela2.layout,
                className="aba", selected_className="aba-ativa"),
        dcc.Tab(label="Tela 3 · Litoral", value="tela3", children=tela3.layout,
                className="aba", selected_className="aba-ativa"),
    ]),
])


@app.callback(
    Output("nivel-texto", "children"),
    Output("kpi-pessoas", "children"), Output("kpi-pessoas-detalhe", "children"),
    Output("kpi-predios", "children"), Output("kpi-predios-detalhe", "children"),
    Output("kpi-bairros", "children"), Output("kpi-bairros-detalhe", "children"),
    Output("grafico-mapa", "figure"), Output("mapa-subtitulo", "children"),
    Output("grafico-ranking", "figure"), Output("ranking-subtitulo", "children"),
    Output("grafico-curva", "figure"), Output("curva-subtitulo", "children"),
    Output("grafico-porcentagem", "figure"), Output("porcentagem-subtitulo", "children"),
    Input("nivel", "value"),
)
def atualizar_tela(nivel):
    nivel = round(nivel, 1)
    no_nivel = df[df["nivel"] == nivel]
    atingidos = no_nivel[no_nivel["affected_buildings"] > 0]
    pessoas = int(no_nivel["affected_population"].sum())
    predios = int(no_nivel["affected_buildings"].sum())
    predios_cidade = int(no_nivel["total_buildings"].sum())

    # Indicadores do topo
    texto_nivel = formatar_decimal(nivel) + " m"
    detalhe_pessoas = f"cerca de {formatar_decimal(pessoas / populacao_cidade * 100, 0)}% da população da cidade"
    detalhe_predios = f"{formatar_decimal(predios / predios_cidade * 100, 0)}% dos prédios da cidade"
    texto_bairros = f"{len(atingidos)} de {total_bairros}"
    detalhe_bairros = "com pelo menos 1 prédio alagado"

    # Mapa: bairro sem agua fica cinza; com agua vai do roxo claro (pouco alagado)
    # ao roxo escuro (todo alagado). A legenda fica embaixo do mapa.
    figura_mapa = go.Figure(go.Choroplethmap(
        geojson=mapa_bairros, locations=no_nivel["bairro"], z=no_nivel["percentage"],
        featureidkey="properties.bairro", zmin=0, zmax=100,
        colorscale=[[0, "#6B6B6B"], [0.001, "#6B6B6B"], [0.002, "#E3D2FA"], [0.5, ROXO], [1, "#3D1472"]],
        marker_line_color=PRETO, marker_line_width=0.6, showscale=False,
        customdata=no_nivel["affected_population"],
        hovertemplate="<b>%{location}</b><br>%{z:.0f}% dos prédios alagados"
                      "<br>%{customdata:,.0f} pessoas afetadas<extra></extra>",
    ))
    figura_mapa.update_layout(
        map=dict(style="carto-darkmatter", center=dict(lat=-30.1, lon=-51.17), zoom=10.1),
        uirevision="mapa",
    )
    aplicar_estilo(figura_mapa, 400)
    # No mapa, clicar e arrastar move o mapa
    figura_mapa.update_layout(margin=dict(l=0, r=0, t=0, b=0), dragmode="pan")
    subtitulo_mapa = "Passe o mouse sobre um bairro para ver os números. Quanto mais escuro o roxo, mais alagado."

    # Ranking: os 11 bairros com mais pessoas afetadas; o primeiro fica em laranja
    ranking = no_nivel[no_nivel["affected_population"] > 0].nlargest(11, "affected_population")
    ranking = ranking.iloc[::-1]
    cores_ranking = [ROXO] * len(ranking)
    if len(ranking) > 0:
        cores_ranking[-1] = LARANJA
    figura_ranking = go.Figure(go.Bar(
        x=ranking["affected_population"], y=ranking["bairro"], orientation="h", marker_color=cores_ranking,
        text=[formatar_numero(valor) for valor in ranking["affected_population"]],
        textposition="outside", textfont=dict(color=BRANCO), cliponaxis=False,
        hovertemplate="%{y}: %{x:,.0f} pessoas<extra></extra>",
    ))
    aplicar_estilo(figura_ranking, 440)
    figura_ranking.update_xaxes(visible=False)
    figura_ranking.update_layout(margin=dict(l=8, r=60, t=8, b=8))
    figura_ranking.update_yaxes(tickfont=dict(color=BRANCO))
    if len(ranking) > 0:
        primeiro = ranking.iloc[-1]
        subtitulo_ranking = (f"{primeiro['bairro']} lidera, com {formatar_numero(primeiro['affected_population'])} "
                             f"pessoas e {formatar_decimal(primeiro['percentage'], 0)}% dos prédios alagados.")
    else:
        subtitulo_ranking = "Nenhum bairro tem pessoas afetadas neste nível."

    # Curva da cidade inteira: linha roxa, nivel escolhido e recorde de 2024 em laranja
    figura_curva = go.Figure(go.Scatter(
        x=pessoas_por_nivel.index, y=pessoas_por_nivel.values, mode="lines",
        line=dict(color=ROXO, width=3), fill="tozeroy", fillcolor="rgba(132, 69, 204, 0.15)",
        hovertemplate="%{x:.1f} m: %{y:,.0f} pessoas<extra></extra>",
    ))
    figura_curva.add_vline(x=RECORDE_2024, line=dict(color=LARANJA, dash="dash", width=1.5))
    figura_curva.add_annotation(x=RECORDE_2024, y=1, yref="paper", text="maio de 2024: 5,35 m",
                                showarrow=False, xanchor="left", xshift=6, font=dict(color=LARANJA, size=11))
    figura_curva.add_trace(go.Scatter(
        x=[nivel], y=[pessoas], mode="markers", marker=dict(color=LARANJA, size=13, line=dict(color=BRANCO, width=2)),
        hovertemplate="nível escolhido: %{x:.1f} m<br>%{y:,.0f} pessoas<extra></extra>",
    ))
    aplicar_estilo(figura_curva, 240)
    figura_curva.update_xaxes(title="nível do Guaíba (m)", dtick=1, ticksuffix=" m")
    figura_curva.update_yaxes(tickformat=",.0f", rangemode="tozero")
    subtitulo_curva = (f"Toda a cidade, de 3 a 10 m. A {formatar_decimal(nivel)} m são "
                       f"{formatar_numero(pessoas)} pessoas afetadas (ponto laranja).")

    # Porcentagem de predios alagados em cada bairro atingido
    por_bairro = atingidos.sort_values("percentage").copy()
    altura_porcentagem = max(220, 18 * len(por_bairro) + 30)
    figura_porcentagem = go.Figure(go.Bar(
        x=por_bairro["percentage"], y=por_bairro["bairro"], orientation="h", marker_color=ROXO,
        text=[formatar_decimal(valor, 0) + "%" for valor in por_bairro["percentage"]],
        textposition="outside", textfont=dict(color=CINZA_TEXTO, size=11), cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}% dos prédios<extra></extra>",
    ))
    aplicar_estilo(figura_porcentagem, altura_porcentagem)
    figura_porcentagem.update_xaxes(range=[0, 110], ticksuffix="%", side="top")
    figura_porcentagem.update_yaxes(tickfont=dict(color=BRANCO, size=11))
    totalmente = int((atingidos["percentage"] >= 99.95).sum())
    subtitulo_porcentagem = (f"{len(atingidos)} bairros atingidos; {totalmente} ficam totalmente alagados. "
                             "Role para ver todos.")
    if len(atingidos) == 0:
        subtitulo_porcentagem = "Nenhum bairro atingido neste nível."

    return (
        texto_nivel,
        formatar_numero(pessoas), detalhe_pessoas,
        formatar_numero(predios), detalhe_predios,
        texto_bairros, detalhe_bairros,
        figura_mapa, subtitulo_mapa,
        figura_ranking, subtitulo_ranking,
        figura_curva, subtitulo_curva,
        figura_porcentagem, subtitulo_porcentagem,
    )


if __name__ == "__main__":
    app.run(debug=False)
