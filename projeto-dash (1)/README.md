# Dashboard da Google Play Store

Dashboard interativo feito com **Plotly Dash** para explorar como categorias, tipos de app (gratuito/pago), notas, instalações e datas de atualização se comportam na loja de aplicativos do Android. Os dados são pré-processados com **pandas** antes de alimentar os gráficos.

## Dataset

- **Nome:** Google Play Store Apps
- **Fonte:** Kaggle - https://www.kaggle.com/datasets/lava18/google-play-store-apps
- **Tamanho original:** 10.841 linhas e 13 colunas (arquivo `googleplaystore.csv`)
- **Tamanho após a limpeza:** 8.196 linhas e 13 colunas

## Problemas encontrados e tratamento

Exploração feita com `head()`, `info()`, `describe()`, `isna().sum()` e `value_counts()` (função `explorar` em `preprocessamento.py`).

| Problema encontrado | Tratamento |
|---|---|
| 1 linha corrompida (deslocada): `Category = '1.9'` e `Type = '0'` | Removida |
| 483 linhas totalmente duplicadas | `drop_duplicates()` |
| 1.181 apps repetidos pelo nome (mesmo app em mais de uma linha) | Mantido o registro com mais avaliações (`sort_values` + `drop_duplicates(subset='App')`) |
| 1.474 apps sem `Rating` | `dropna`: sem nota o app não entra nas análises de avaliação |
| 1 linha sem `Type` e 1 sem `Content Rating` | `dropna`: poucos casos e colunas usadas nos filtros |
| `Reviews` guardado como texto | `astype(int)` |
| `Installs` como texto (`"10,000+"`) | Remoção de `+` e `,` e `astype(int)` |
| `Price` como texto (`"$4.99"`) | Remoção do `$` e `astype(float)` |
| `Size` como texto (`"19M"`, `"800k"`) e 1.695 apps com `"Varies with device"` | Convertido para MB numérico; "Varies with device" virou valor ausente **de propósito** (preencher com média/mediana inventaria um tamanho) |
| `Last Updated` como texto (`"January 7, 2018"`) | `pd.to_datetime` |
| Categorias em `MAIUSCULO_COM_UNDERLINE` e valores em inglês | `str.replace` + `str.title`; tradução de `Free/Paid` e das classificações etárias com `replace` |
| Colunas sem uso (`Genres`, `Current Ver`, `Android Ver`) | Removidas com `drop` |

**Colunas criadas:** `ano_atualizacao`, `mes_atualizacao` e `faixa_instalacoes` (de "Até 1 mil" a "Mais de 10 mi").

**Colunas renomeadas para português:** `app`, `categoria`, `nota`, `avaliacoes`, `tamanho_mb`, `instalacoes`, `tipo`, `preco`, `classificacao`, `ultima_atualizacao`.

## Funcionalidades do dashboard

- **4 filtros:** categoria (dropdown múltiplo), tipo do app (radio), ano da última atualização (range slider) e nota mínima (slider).
- **4 indicadores (KPIs):** quantidade de apps, nota média, soma das instalações e app mais avaliado.
- **5 gráficos:** barras (top 10 categorias), histograma (notas), linha (apps por ano), pizza (gratuitos x pagos) e boxplot (nota por faixa de instalações).
- Um único callback atualiza todos os KPIs e gráficos; se os filtros não retornarem nenhum app, o dashboard mostra uma mensagem em vez de quebrar.

## Como instalar e executar

```bash
# 1. (opcional) criar ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# 2. instalar dependências
pip install -r requirements.txt

# 3. (opcional) regerar o dataset limpo em data/dataset_limpo.csv
python preprocessamento.py

# 4. rodar o dashboard
python app.py
```

Abra http://127.0.0.1:8050 no navegador.

## Estrutura do projeto

```
projeto-dash/
├── data/
│   ├── dataset_original.csv
│   └── dataset_limpo.csv
├── preprocessamento.py   # função preparar_dados()
├── app.py                # layout + callbacks
├── requirements.txt
└── README.md
```

## Captura de tela

> TODO: rodar o app, tirar um print do dashboard e salvar como `captura.png`, depois trocar esta linha por `![Dashboard](captura.png)`.

## Deploy

> TODO: preencher o link só se fizer o deploy (Render). Caso contrário, apagar esta seção.

## Integrantes

> TODO: colocar os nomes.

## Uso de IA

> TODO: ajustar este texto para refletir o que realmente foi feito.

Foi usado o Claude (Anthropic) como apoio nas seguintes etapas:

- **Entendimento do projeto:** pedido de explicação do que o script de pré-processamento já fazia e conferência dos requisitos do enunciado.
- **Pré-processamento:** revisão do `preprocessamento.py` e ajuste para o formato exigido (função `preparar_dados(caminho)`, salvamento em `data/`).
- **Dashboard:** geração da primeira versão do `app.py` (layout, filtros, KPIs, gráficos e callback), seguida de explicação do código e testes.

Todo o código foi lido, testado e é explicável pelos integrantes.
