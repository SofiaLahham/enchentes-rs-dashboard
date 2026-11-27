# Enchentes no RS: dashboard interativo

Dashboard interativo sobre as enchentes no Rio Grande do Sul, feito em Python para o Projeto
Extensionista da disciplina Coleta, Preparação e Análise de Dados (PUCRS), em parceria com o INCT SiMAI.

## O problema
Em maio de 2024, o Guaíba chegou a 5,35 m, a maior marca da história.
A ferramenta atual que mostra a simulação de alagamento do INCT SiMAI é lenta e instável,
o que dificulta o acesso da Defesa Civil, da imprensa e dos moradores.

## O que o dashboard responde
- **Tela 1 · Simulação do INCT:** se o Guaíba chegar a X metros, quais bairros de Porto Alegre e quantas
  pessoas são afetados?
- **Tela 2 · Saúde:** quais serviços de saúde (hemodiálise, oncologia, hospitais, unidades básicas e a
  central de remédios) ficam em bairros alagados, e a partir de qual nível do rio?
- **Tela 3 · Litoral:** quando o Guaíba sobe, quantas pessoas deixam Porto Alegre rumo ao litoral norte,
  e quantas cada cidade recebe?

## Dashboard online
Acesse sem instalar nada: **https://enchentes-rs-dashboard.onrender.com**

O site fica em um plano gratuito, que "dorme" quando não é usado. Na primeira vez que é aberto, ele pode levar
cerca de 1 minuto para carregar.

---

## Passo a passo para rodar no seu computador

### Antes de começar: como o dashboard funciona
O dashboard é um programa em Python que, quando é ligado, cria um site **dentro do seu próprio computador**.
Funciona em duas partes, que precisam estar abertas ao mesmo tempo:

| Parte | O que é | O que você faz nela |
|---|---|---|
| **Terminal** (PowerShell no Windows) | é onde o programa fica **ligado**, como um motor | digita um comando para ligar e **deixa a janela aberta** |
| **Navegador** (Chrome, Edge...) | é onde você **vê e usa** o site | digita o endereço `http://127.0.0.1:8050` |

Por isso, se o terminal for fechado, o site desliga e o navegador mostra "Não é possível acessar esse site".
O endereço `127.0.0.1` quer dizer "este computador": o site só abre no computador em que o terminal está ligado.

**Resumo dos comandos** (detalhados nos passos abaixo):
```
cd caminho\da\pasta\enchentes-rs-dashboard
pip install -r requirements.txt
python app/app.py
```
Depois, abra `http://127.0.0.1:8050` no navegador.

### Passo 1: instalar o Python
Baixe e instale o Python 3.11 ou mais novo em [python.org/downloads](https://www.python.org/downloads/).
No Windows, marque a opção **"Add Python to PATH"** durante a instalação.

Para conferir se deu certo, abra o terminal (no Windows, o PowerShell) e digite:
```
python --version
```
Deve aparecer algo como `Python 3.12.0`.

### Passo 2: baixar o projeto
Escolha um dos dois jeitos:
- **Pelo site do GitHub:** clique no botão verde **Code** e depois em **Download ZIP**. Descompacte o arquivo.
- **Pelo terminal, com o Git instalado:**
```
git clone https://github.com/SofiaLahham/enchentes-rs-dashboard.git
```

### Passo 3: abrir o terminal dentro da pasta do projeto
1. Abra o terminal: no Windows, aperte a tecla **Windows**, digite **PowerShell** e aperte **Enter**.
2. O terminal abre em outra pasta (por exemplo `C:\Users\SeuUsuario`). É preciso **entrar na pasta do projeto**
   com o comando `cd`, seguido do caminho da pasta entre aspas. Exemplo:
```
cd "C:\Users\SeuUsuario\Downloads\enchentes-rs-dashboard"
```
3. Confira: a linha do terminal deve terminar com o nome da pasta, por exemplo
   `PS C:\Users\SeuUsuario\Downloads\enchentes-rs-dashboard>`.

Dica: para descobrir o caminho, abra a pasta no Explorador de Arquivos, clique na barra de endereço
lá em cima e copie o texto.

Todos os comandos a seguir precisam ser rodados **dentro dessa pasta**. Se fechar o terminal e abrir de novo,
é preciso repetir o `cd`.

### Passo 4: instalar as bibliotecas
```
pip install -r requirements.txt
```
Isso instala o pandas, o plotly, o Dash e as outras bibliotecas usadas. Só é preciso fazer uma vez.

### Passo 5: ligar o dashboard
Escolha **um** dos jeitos abaixo.

**Jeito A: pelo terminal (PowerShell no Windows, Terminal no Mac)**
1. Com o terminal dentro da pasta do projeto (Passo 3), digite:
```
python app/app.py
```
2. Espere aparecer a mensagem:
```
Dash is running on http://127.0.0.1:8050/
```

**Jeito B: pelo VS Code**
1. Abra o VS Code e vá em **File → Open Folder**. Escolha a pasta do projeto (a que tem este README).
2. Abra o terminal do VS Code: menu **Terminal → New Terminal** (ou as teclas **Ctrl + '**).
3. No terminal que abriu embaixo, digite:
```
python app/app.py
```
4. Espere aparecer `Dash is running on http://127.0.0.1:8050/`.

Também dá para abrir o arquivo `app/app.py` e clicar no botão **▶ (Run Python File)**, no canto superior
direito do VS Code.

### Passo 6: abrir o dashboard no navegador (Chrome, Edge ou outro)
1. Abra o navegador.
2. Na barra de endereço (onde se digita o site), escreva exatamente:
```
http://127.0.0.1:8050
```
3. Aperte **Enter**.
4. O dashboard abre na **Tela 1**. O mapa leva alguns segundos para aparecer.

Atalho: no terminal (ou no terminal do VS Code), segure **Ctrl** e clique no endereço
`http://127.0.0.1:8050/` que aparece na mensagem. O navegador abre sozinho.

> **Importante:** o endereço `127.0.0.1` quer dizer "este computador". O dashboard só funciona
> **enquanto o terminal estiver aberto**. Se fechar o terminal ou o VS Code, o dashboard desliga e o
> navegador mostra "Não é possível acessar esse site". Para desligar de propósito, clique no terminal e
> aperte **Ctrl + C**.

---

## Como usar o dashboard
As três telas ficam em botões no topo da página.

**Tela 1 · Simulação do INCT**
1. Arraste a barra **Nível do Guaíba** (de 3 m a 10 m).
2. Os números do topo, o mapa e os gráficos mudam juntos.
3. No mapa, quanto mais escuro o roxo, mais alagado está o bairro. Passe o mouse sobre um bairro para ver os números.

**Tela 2 · Saúde**
1. Arraste a barra do nível do rio.
2. Os pontos grandes no mapa são serviços de saúde em bairros alagados naquele nível.
3. Marque ou desmarque os tipos de serviço em cima do mapa.
4. Em **Encontre outro atendimento**, escolha o tipo de serviço e o seu bairro para ver os 3 mais próximos em bairros sem água.

**Tela 3 · Litoral**
1. Escolha a **praça de pedágio** no topo.
2. O gráfico mostra, dia a dia, quantos veículos a mais seguiram para o litoral do que voltaram.
3. O mapa mostra quantas pessoas cada cidade do litoral recebeu. Passe o mouse para ver a fonte.

---

## Problemas comuns
| O que aparece | O que fazer |
|---|---|
| `can't open file ... app.py` | O terminal não está na pasta do projeto. Volte ao Passo 3. |
| `No module named 'dash'` | As bibliotecas não foram instaladas. Volte ao Passo 4. |
| `Não é possível acessar esse site` | O dashboard está desligado. Rode de novo o Passo 5 e deixe o terminal aberto. Confira também se o endereço termina em **8050** (e não 5000 ou outro número). |
| `Address already in use` ou a porta 8050 ocupada | Já tem um dashboard ligado em outro terminal. Feche o outro terminal (ou aperte Ctrl + C nele) e rode de novo. |
| A página abre, mas mostra uma versão antiga | Aperte **Ctrl + Shift + R** no navegador. |

---

## (Opcional) Baixar os dados de novo
Os dados já estão na pasta `dados/`, então este passo **não é necessário** para abrir o dashboard.
Ele serve para atualizar as bases a partir das fontes:
```
python scripts/converter_bairros.py
python scripts/coleta_cnes.py
python scripts/preparar_saude.py
python scripts/coleta_antt.py
python scripts/coleta_ibge_litoral.py
```
- `coleta_antt.py` lê o arquivo diário da ANTT (cerca de 300 MB) e guarda só as praças da Freeway e da BR-101.
- `coleta_cnes.py` faz um pedido por página na API do CNES e leva alguns minutos.
- `dados/processados/inct_limpo.json` é gerado pelo notebook `notebooks/limpeza.ipynb` (Fase 2).

---

## Dados
| Fonte | Conteúdo | Recorte | Coleta | Usada em |
|---|---|---|---|---|
| INCT SiMAI | Simulação de alagamento por bairro (3 m a 10 m) | Porto Alegre | Arquivo JSON fornecido | Telas 1 e 2 |
| ObservaPOA (Prefeitura) | Limites oficiais dos 94 bairros | Porto Alegre | Download (KML) | Telas 1 e 2 |
| CNES (Ministério da Saúde) | Estabelecimentos de saúde com endereço e coordenadas | Porto Alegre | API | Tela 2 |
| ANTT | Veículos por dia nas praças de pedágio | Freeway e BR-101, 2024 | Dados abertos (CSV) | Tela 3 |
| IBGE | Censo 2022, estimativa 2024 e contorno dos municípios | Litoral norte | API | Tela 3 |
| Jornal do Comércio (16/06/2024) | Pessoas recebidas por cidade, informadas pelas prefeituras | Litoral norte | Reportagem | Tela 3 |

Bases usadas nas Fases 1 e 2 que não entraram no dashboard (continuam no repositório, porque o notebook de
análise exploratória usa os arquivos):
- **ANA** (nível do Guaíba no Cais Mauá): a estação parou de medir em 02/05/2024, antes do pico.
- **UFRGS** (Zenodo, municípios atingidos): o dashboard passou a focar em Porto Alegre e no litoral norte.

## Estrutura do repositório
```
enchentes-rs-dashboard/
├── README.md
├── requirements.txt
├── app/                 # dashboard (app.py = Tela 1 e botões; tela2.py; tela3.py; assets/estilo.css)
├── scripts/             # coleta e preparação dos dados
├── notebooks/           # limpeza e análise exploratória (Fase 2)
├── dados/
│   ├── originais/       # dados como vieram das fontes
│   └── processados/     # dados limpos usados pelo dashboard
└── relatorios/          # relatórios das fases
```

## Tecnologias
Python · pandas · requests · plotly · Dash

## Dupla
- Sofia
- Bernardo
