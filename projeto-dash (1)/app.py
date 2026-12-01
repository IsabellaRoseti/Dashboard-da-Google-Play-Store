"""
Dashboard interativo - Google Play Store
Fonte dos dados: Kaggle (Google Play Store Apps).

Executar:  python app.py   ->  http://127.0.0.1:8050
"""
from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go

from preprocessamento import preparar_dados, ORDEM_FAIXAS, CAMINHO_ORIGINAL

df = preparar_dados(CAMINHO_ORIGINAL)

ANO_MIN = int(df['ano_atualizacao'].min())
ANO_MAX = int(df['ano_atualizacao'].max())

COR = '#2E7D6B' 

def fmt_inteiro(n):
    """12345 -> '12.345'"""
    return f'{int(n):,}'.replace(',', '.')


def fmt_abreviado(n):
    """1_500_000 -> '1,5 mi'"""
    for limite, sufixo in [(1e9, 'bi'), (1e6, 'mi'), (1e3, 'mil')]:
        if n >= limite:
            return f'{n / limite:.1f} {sufixo}'.replace('.', ',')
    return fmt_inteiro(n)


def figura_vazia(titulo):
    """RNF02: gráfico com mensagem, usado quando os filtros não retornam linhas."""
    fig = go.Figure()
    fig.update_layout(
        title=titulo,
        template='plotly_white',
        xaxis={'visible': False},
        yaxis={'visible': False},
        annotations=[{'text': 'Nenhum app encontrado para os filtros selecionados',
                      'xref': 'paper', 'yref': 'paper', 'showarrow': False,
                      'font': {'size': 14}}])
    return fig


def cartao_kpi(titulo, id_valor):
    """Caixinha de indicador (KPI) com título e valor."""
    return html.Div([
        html.Div(titulo, style={'fontSize': '13px', 'color': '#666'}),
        html.Div('-', id=id_valor,
                 style={'fontSize': '26px', 'fontWeight': 'bold', 'color': COR}),
    ], style={'flex': '1', 'minWidth': '180px', 'padding': '14px',
              'background': 'white', 'borderRadius': '8px',
              'boxShadow': '0 1px 4px rgba(0,0,0,0.12)'})


def caixa_filtro(titulo, componente):
    """Envolve um filtro com um rótulo."""
    return html.Div([
        html.Label(titulo, style={'fontWeight': 'bold', 'fontSize': '14px'}),
        componente,
    ], style={'flex': '1', 'minWidth': '240px', 'padding': '12px',
              'background': 'white', 'borderRadius': '8px',
              'boxShadow': '0 1px 4px rgba(0,0,0,0.12)'})


app = Dash(__name__)
app.title = 'Google Play Store'
server = app.server 

app.layout = html.Div([
    html.H1('Dashboard da Google Play Store'),
    html.P('Explore como categorias, tipos de app, notas e instalações se '
           'comportam na loja de aplicativos do Android. '
           'Fonte dos dados: Kaggle - Google Play Store Apps.'),


    html.Div([
        caixa_filtro('Categoria', dcc.Dropdown(
            id='filtro-categoria',
            options=sorted(df['categoria'].unique()),
            value=[], multi=True, placeholder='Todas as categorias')),
        caixa_filtro('Tipo do app', dcc.RadioItems(
            id='filtro-tipo',
            options=['Todos', 'Gratuito', 'Pago'], value='Todos',
            inline=True, inputStyle={'marginLeft': '10px', 'marginRight': '4px'})),
        caixa_filtro('Ano da última atualização', dcc.RangeSlider(
            id='filtro-anos',
            min=ANO_MIN, max=ANO_MAX, step=1, value=[ANO_MIN, ANO_MAX],
            marks={a: str(a) for a in range(ANO_MIN, ANO_MAX + 1)})),
        caixa_filtro('Nota mínima', dcc.Slider(
            id='filtro-nota-minima',
            min=1, max=5, step=0.5, value=1,
            marks={n: str(n) for n in range(1, 6)})),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap', 'marginBottom': '16px'}),

    html.Div([
        cartao_kpi('Apps', 'kpi-apps'),
        cartao_kpi('Nota média', 'kpi-nota'),
        cartao_kpi('Instalações (soma)', 'kpi-instalacoes'),
        cartao_kpi('App mais avaliado', 'kpi-app-top'),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap', 'marginBottom': '16px'}),

    html.Div([
        dcc.Graph(id='grafico-categorias'),
        dcc.Graph(id='grafico-notas'),
        dcc.Graph(id='grafico-anos'),
        dcc.Graph(id='grafico-tipo'),
        dcc.Graph(id='grafico-faixas'),
    ], style={'display': 'grid',
              'gridTemplateColumns': 'repeat(auto-fit, minmax(440px, 1fr))',
              'gap': '16px'}),
], style={'maxWidth': '1300px', 'margin': '0 auto', 'padding': '20px',
          'fontFamily': 'Arial, sans-serif', 'background': '#F4F6F5'})


@app.callback(
    Output('kpi-apps', 'children'),
    Output('kpi-nota', 'children'),
    Output('kpi-instalacoes', 'children'),
    Output('kpi-app-top', 'children'),
    Output('grafico-categorias', 'figure'),
    Output('grafico-notas', 'figure'),
    Output('grafico-anos', 'figure'),
    Output('grafico-tipo', 'figure'),
    Output('grafico-faixas', 'figure'),
    Input('filtro-categoria', 'value'),
    Input('filtro-tipo', 'value'),
    Input('filtro-anos', 'value'),
    Input('filtro-nota-minima', 'value'),
)
def atualizar_dashboard(categorias, tipo, anos, nota_minima):
    dff = df.copy()

    if categorias: 
        dff = dff[dff['categoria'].isin(categorias)]
    if tipo != 'Todos':
        dff = dff[dff['tipo'] == tipo]
    dff = dff[dff['ano_atualizacao'].between(anos[0], anos[1])]
    dff = dff[dff['nota'] >= nota_minima]


    if dff.empty:
        vazios = [figura_vazia(t) for t in (
            'Top 10 categorias com mais apps', 'Distribuição das notas',
            'Apps atualizados por ano', 'Gratuitos x Pagos',
            'Nota por faixa de instalações')]
        return ('0', '-', '-', '-', *vazios)

    kpi_apps = fmt_inteiro(len(dff))
    kpi_nota = f"{dff['nota'].mean():.2f}".replace('.', ',')
    kpi_instalacoes = fmt_abreviado(dff['instalacoes'].sum())
    kpi_app_top = dff.loc[dff['avaliacoes'].idxmax(), 'app']

    # Gráfico 1: barras - top 10 categorias por quantidade de apps
    por_categoria = (dff.groupby('categoria').size().reset_index(name='qtd_apps')
                     .sort_values('qtd_apps', ascending=False).head(10)
                     .sort_values('qtd_apps'))
    fig_categorias = px.bar(
        por_categoria, x='qtd_apps', y='categoria', orientation='h',
        title='Top 10 categorias com mais apps',
        labels={'qtd_apps': 'Quantidade de apps', 'categoria': 'Categoria'},
        color_discrete_sequence=[COR], template='plotly_white')

  # Gráfico 2: histograma - distribuição das notas
    fig_notas = px.histogram(
        dff, x='nota', nbins=20, title='Distribuição das notas',
        labels={'nota': 'Nota', 'count': 'Quantidade de apps'},
        color_discrete_sequence=[COR], template='plotly_white')
    fig_notas.update_layout(yaxis_title='Quantidade de apps')

    # Gráfico 3: linha - apps atualizados por ano
    por_ano = dff.groupby('ano_atualizacao').size().reset_index(name='qtd_apps')
    fig_anos = px.line(
        por_ano, x='ano_atualizacao', y='qtd_apps', markers=True,
        title='Apps atualizados por ano',
        labels={'ano_atualizacao': 'Ano da última atualização',
                'qtd_apps': 'Quantidade de apps'},
        color_discrete_sequence=[COR], template='plotly_white')
    fig_anos.update_xaxes(dtick=1)

    # Gráfico 4: pizza - gratuitos x pagos
    por_tipo = dff.groupby('tipo').size().reset_index(name='qtd_apps')
    fig_tipo = px.pie(
        por_tipo, names='tipo', values='qtd_apps', title='Gratuitos x Pagos',
        labels={'tipo': 'Tipo', 'qtd_apps': 'Quantidade de apps'},
        color='tipo', color_discrete_map={'Gratuito': COR, 'Pago': '#E8A33D'},
        template='plotly_white')

    # Gráfico 5: boxplot - nota por faixa de instalações
    fig_faixas = px.box(
        dff, x='faixa_instalacoes', y='nota',
        category_orders={'faixa_instalacoes': ORDEM_FAIXAS},
        title='Nota por faixa de instalações',
        labels={'faixa_instalacoes': 'Faixa de instalações', 'nota': 'Nota'},
        color_discrete_sequence=[COR], template='plotly_white')

    return (kpi_apps, kpi_nota, kpi_instalacoes, kpi_app_top,
            fig_categorias, fig_notas, fig_anos, fig_tipo, fig_faixas)


if __name__ == '__main__':
    app.run(debug=True)
