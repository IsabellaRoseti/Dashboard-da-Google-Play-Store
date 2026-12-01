"""
Pré-processamento do dataset Google Play Store (Kaggle).

Uso:
    python preprocessamento.py   -> explora o dataset, limpa e salva data/dataset_limpo.csv
    from preprocessamento import preparar_dados   -> usado pelo app.py
"""
import os
import pandas as pd

PASTA = os.path.dirname(os.path.abspath(__file__))
CAMINHO_ORIGINAL = os.path.join(PASTA, 'data', 'dataset_original.csv')
CAMINHO_LIMPO = os.path.join(PASTA, 'data', 'dataset_limpo.csv')

ORDEM_FAIXAS = ['Até 1 mil', '1 mil a 100 mil', '100 mil a 1 mi',
                '1 mi a 10 mi', 'Mais de 10 mi']


def explorar(df):
    """RP01: exploração do dataset ANTES da limpeza."""
    print(df.head())
    df.info()
    print(df.describe())
    print(df.isna().sum())
    print('Duplicadas:', df.duplicated().sum())
    print(df['Type'].value_counts(dropna=False))
    print(df['Installs'].value_counts())


def converter_tamanho(valor):
    """Converte '19M' -> 19.0 e '800k' -> 0.78 (em MB). 'Varies with device' vira NaN."""
    if valor.endswith('M'):
        return float(valor[:-1])
    if valor.endswith('k'):
        return float(valor[:-1]) / 1024
    return None


def preparar_dados(caminho):
    """RP08: pipeline completo. Recebe o caminho do CSV bruto e devolve o DataFrame limpo."""
    df = pd.read_csv(caminho)

    df = df[df['Category'] != '1.9'].copy()


    df = df.drop_duplicates()

    df = df.dropna(subset=['Type', 'Content Rating'])

    df = df.dropna(subset=['Rating'])

    df = df[df['Type'].isin(['Free', 'Paid'])]

    df['Reviews'] = df['Reviews'].astype(int)
    df['Installs'] = (df['Installs'].str.replace('+', '', regex=False)
                      .str.replace(',', '', regex=False).astype(int))
    df['Price'] = df['Price'].str.replace('$', '', regex=False).astype(float)
    df['Size'] = df['Size'].apply(converter_tamanho)
    df['Last Updated'] = pd.to_datetime(df['Last Updated'], format='%B %d, %Y')

    df['App'] = df['App'].str.strip()

    df = df.sort_values('Reviews', ascending=False)
    df = df.drop_duplicates(subset='App', keep='first')

    df['Category'] = df['Category'].str.replace('_', ' ').str.title()
    df['Type'] = df['Type'].replace({'Free': 'Gratuito', 'Paid': 'Pago'})
    df['Content Rating'] = df['Content Rating'].replace({
        'Everyone': 'Livre', 'Everyone 10+': '10+', 'Teen': '12+',
        'Mature 17+': '17+', 'Adults only 18+': '18+',
        'Unrated': 'Sem classificação'})

    df['ano_atualizacao'] = df['Last Updated'].dt.year
    df['mes_atualizacao'] = df['Last Updated'].dt.month
    df['faixa_instalacoes'] = pd.cut(
        df['Installs'],
        bins=[-1, 1_000, 100_000, 1_000_000, 10_000_000, float('inf')],
        labels=ORDEM_FAIXAS)

    df = df.drop(columns=['Genres', 'Current Ver', 'Android Ver'])

    df = df.rename(columns={
        'App': 'app', 'Category': 'categoria', 'Rating': 'nota',
        'Reviews': 'avaliacoes', 'Size': 'tamanho_mb',
        'Installs': 'instalacoes', 'Type': 'tipo', 'Price': 'preco',
        'Content Rating': 'classificacao',
        'Last Updated': 'ultima_atualizacao'})

    return df.reset_index(drop=True)


if __name__ == '__main__':
    bruto = pd.read_csv(CAMINHO_ORIGINAL)
    explorar(bruto)

    df_limpo = preparar_dados(CAMINHO_ORIGINAL)

    df_limpo.to_csv(CAMINHO_LIMPO, index=False)
    print(f'\nSalvo em {CAMINHO_LIMPO}: {df_limpo.shape[0]} linhas, {df_limpo.shape[1]} colunas')
