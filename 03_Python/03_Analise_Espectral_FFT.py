
"""
============================================================
TRABALHO DE CONCLUSÃO DE CURSO - TCC
============================================================

Título:
Desenvolvimento de uma plataforma embarcada para aquisição
e transmissão sem fio de sinais de aceleração aplicada
ao monitoramento de sistemas rotativos.

Autor: Jefferson Jese de Arruda Botelho Leles
Orientador: Prof. Dr. Alberto Willian Mascarenhas
Instituição: IFMT - Campus Cuiabá - Cel. Octayde Jorge da Silva
Curso: Engenharia de Controle e Automação
Ano: 2026

Ambiente de desenvolvimento:
- Python
- PyCharm
- Biblioteca Pandas
- Biblioteca NumPy
- Biblioteca Matplotlib
- Módulo os

Finalidade:
Análise espectral dos sinais de aceleração Y1, Y2 e Y3,
obtidos experimentalmente pela plataforma embarcada
baseada no ESP32-S3 e em três acelerômetros ADXL345.

Funcionalidades:
- Leitura dos registros experimentais.
- Determinação da frequência efetiva dos registros.
- Remoção da componente contínua dos sinais.
- Aplicação da Transformada Rápida de Fourier (FFT).
- Identificação das frequências dominantes.
- Determinação das magnitudes espectrais.
- Comparação com a frequência mecânica de referência.
- Cálculo dos erros percentuais.
- Representação gráfica dos espectros.
- Exportação das figuras em alta resolução.

Nota:
Versão acadêmica revisada após a defesa do TCC.

Foram preservados os procedimentos matemáticos originais,
incluindo a referência temporal do computador (msPC),
a remoção da média, a normalização espectral e a
identificação das frequências dominantes.

A FFT utiliza o intervalo temporal médio como aproximação
do espaçamento uniforme entre os registros.

============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ============================================================
# 1. CONFIGURAÇÃO DO ENSAIO EXPERIMENTAL
# ============================================================

# Rotação nominal configurada no inversor de frequência.
rpm_nominal = 30

# Rotação medida experimentalmente pelo tacômetro.
rpm_tacometro = 32

# Arquivo CSV correspondente ao ensaio.
arquivo = f"DADOS_COMPLETO_{rpm_nominal}RPM.csv"

# Pasta destinada ao armazenamento dos resultados.
pasta_saida = "resultados_fft"

os.makedirs(
    pasta_saida,
    exist_ok=True
)

# Verificação da velocidade mecânica de referência.
if not np.isfinite(rpm_tacometro) or rpm_tacometro <= 0:
    raise ValueError(
        "A rotação medida pelo tacômetro deve ser positiva."
    )

# ============================================================
# 2. LEITURA DO ARQUIVO CSV
# ============================================================

df = pd.read_csv(
    arquivo,
    sep=";",
    decimal=",",
    engine="python"
)

print("\n==========================================")
print("ANÁLISE FFT DOS TRÊS ACELERÔMETROS")
print("==========================================")
print(f"Arquivo: {arquivo}")
print(f"Rotação nominal: {rpm_nominal} RPM")

# ============================================================
# 3. VERIFICAÇÃO DAS COLUNAS
# ============================================================

colunas_necessarias = [
    "msPC",
    "Y1",
    "Y2",
    "Y3"
]

for coluna in colunas_necessarias:

    if coluna not in df.columns:

        raise ValueError(
            f"A coluna '{coluna}' não foi encontrada."
        )

# ============================================================
# 4. REFERÊNCIA TEMPORAL
# ============================================================

# O algoritmo original utiliza a referência temporal
# do computador, armazenada na coluna msPC.
#
# No Processing:
# msPC_rel = (msPC - tempoInicialPC) / 1000.0
#
# Os valores armazenados no CSV estão em milissegundos.

t = pd.to_numeric(
    df["msPC"],
    errors="coerce"
).to_numpy()

# ============================================================
# 5. LEITURA DOS SINAIS DE ACELERAÇÃO
# ============================================================

# Componentes do eixo Y dos três acelerômetros.
# Unidade de medida: m/s².

Y1 = pd.to_numeric(
    df["Y1"],
    errors="coerce"
).to_numpy()

Y2 = pd.to_numeric(
    df["Y2"],
    errors="coerce"
).to_numpy()

Y3 = pd.to_numeric(
    df["Y3"],
    errors="coerce"
).to_numpy()

# ============================================================
# 6. REMOÇÃO DOS REGISTROS INVÁLIDOS
# ============================================================

# Identificação dos registros numericamente válidos.

dados_validos = (
    np.isfinite(t)
    & np.isfinite(Y1)
    & np.isfinite(Y2)
    & np.isfinite(Y3)
)

# Quantidade de registros descartados.
registros_invalidos = np.count_nonzero(
    ~dados_validos
)

# Aplicação da mesma máscara aos quatro vetores.
t = t[dados_validos]
Y1 = Y1[dados_validos]
Y2 = Y2[dados_validos]
Y3 = Y3[dados_validos]

print(
    f"Registros inválidos removidos: "
    f"{registros_invalidos}"
)

if registros_invalidos > 0:

    print(
        "ATENÇÃO: a remoção de registros pode "
        "introduzir lacunas temporais e afetar a FFT."
    )

# ============================================================
# 7. QUANTIDADE DE REGISTROS
# ============================================================

N = len(t)

if N < 10:

    raise ValueError(
        "Número insuficiente de registros para realizar a FFT."
    )

# Ajuste da referência temporal para iniciar em zero.
t = t - t[0]

# Conversão de milissegundos para segundos.
t = t / 1000.0

# ============================================================
# 8. FREQUÊNCIA EFETIVA DOS REGISTROS
# ============================================================

# Intervalos temporais entre registros consecutivos.
dt = np.diff(t)

# Verificação de intervalos nulos ou negativos.
if np.any(dt <= 0):

    raise ValueError(
        "Foram encontrados intervalos temporais "
        "nulos ou negativos."
    )

# Intervalo temporal médio.
dt_medio = np.mean(dt)

# Frequência efetiva dos registros.
#
# Fs = 1 / dt_medio
#
# Método original utilizado na análise espectral.

Fs = 1.0 / dt_medio

# Resolução nominal do eixo de frequências.
resolucao_fft = Fs / N

# Frequência de Nyquist.
freq_nyquist = Fs / 2.0

# ============================================================
# 9. REMOÇÃO DA COMPONENTE CONTÍNUA
# ============================================================

# Subtração do valor médio de cada sinal.
#
# Y_AC[n] = Y[n] - média(Y)

Y1_sem_offset = Y1 - np.mean(Y1)
Y2_sem_offset = Y2 - np.mean(Y2)
Y3_sem_offset = Y3 - np.mean(Y3)

# ============================================================
# 10. FUNÇÃO PARA CÁLCULO DA FFT
# ============================================================

def calcular_fft(sinal, Fs):

    """
    Calcula o espectro unilateral de magnitude
    de um sinal real.

    Parâmetros:
        sinal: vetor de aceleração.
        Fs: frequência efetiva dos registros.

    Retorno:
        frequencias: eixo de frequências em Hz.
        magnitude: magnitude espectral em m/s².

    A normalização original por 2/N foi preservada.
    Para N par, o bin de Nyquist também recebe esse
    fator, constituindo uma limitação da implementação.
    """

    N = len(sinal)

    # Transformada Rápida de Fourier para sinais reais.
    espectro = np.fft.rfft(sinal)

    # Eixo de frequências.
    frequencias = np.fft.rfftfreq(
        N,
        d=1.0 / Fs
    )

    # Normalização original da magnitude espectral.
    magnitude = (
        2.0 / N
    ) * np.abs(espectro)

    # Anulação da componente contínua.
    magnitude[0] = 0

    return frequencias, magnitude

# ============================================================
# 11. FFT DOS TRÊS SINAIS
# ============================================================

f1, FFT1 = calcular_fft(
    Y1_sem_offset,
    Fs
)

f2, FFT2 = calcular_fft(
    Y2_sem_offset,
    Fs
)

f3, FFT3 = calcular_fft(
    Y3_sem_offset,
    Fs
)

# ============================================================
# 12. IDENTIFICAÇÃO DAS FREQUÊNCIAS DOMINANTES
# ============================================================

# Verificação da existência de conteúdo espectral não nulo.
if any(
    np.max(espectro[1:]) <= 0
    for espectro in (FFT1, FFT2, FFT3)
):

    raise ValueError(
        "Um ou mais sinais não apresentam "
        "conteúdo espectral não nulo."
    )

# Identificação dos índices de maior magnitude.
indice1 = np.argmax(FFT1)
indice2 = np.argmax(FFT2)
indice3 = np.argmax(FFT3)

# Frequências dominantes.
freq_dom_1 = f1[indice1]
freq_dom_2 = f2[indice2]
freq_dom_3 = f3[indice3]

# Magnitudes correspondentes.
mag_dom_1 = FFT1[indice1]
mag_dom_2 = FFT2[indice2]
mag_dom_3 = FFT3[indice3]

# ============================================================
# 13. FREQUÊNCIA MECÂNICA DE REFERÊNCIA
# ============================================================

# Conversão da rotação medida em frequência.
#
# f_ref = RPM / 60

freq_mecanica = rpm_tacometro / 60.0

# ============================================================
# 14. ERROS PERCENTUAIS INDIVIDUAIS
# ============================================================

# Erro percentual absoluto em relação à referência.

erro1 = (
    abs(freq_dom_1 - freq_mecanica)
    / freq_mecanica
) * 100.0

erro2 = (
    abs(freq_dom_2 - freq_mecanica)
    / freq_mecanica
) * 100.0

erro3 = (
    abs(freq_dom_3 - freq_mecanica)
    / freq_mecanica
) * 100.0

# ============================================================
# 15. MÉDIA DAS FREQUÊNCIAS DOMINANTES
# ============================================================

freq_media_fft = np.mean([
    freq_dom_1,
    freq_dom_2,
    freq_dom_3
])

# Erro percentual da frequência média.
#
# Este cálculo não corresponde necessariamente
# à média aritmética dos erros individuais.

erro_freq_media = (
    abs(freq_media_fft - freq_mecanica)
    / freq_mecanica
) * 100.0

# ============================================================
# 16. EXIBIÇÃO DOS RESULTADOS NO TERMINAL
# ============================================================

print("\n==========================================")
print("RESULTADOS DA ANÁLISE ESPECTRAL")
print("==========================================")

print(f"Quantidade de registros: {N}")

print(
    f"Intervalo temporal médio: "
    f"{dt_medio * 1000:.4f} ms"
)

print(
    f"Frequência efetiva dos registros: "
    f"{Fs:.3f} Hz"
)

print(
    f"Resolução espectral nominal: "
    f"{resolucao_fft:.6f} Hz"
)

print(
    f"Frequência de Nyquist: "
    f"{freq_nyquist:.3f} Hz"
)

print(
    f"\nRPM do tacômetro: "
    f"{rpm_tacometro:.2f} RPM"
)

print(
    f"Frequência mecânica de referência: "
    f"{freq_mecanica:.6f} Hz"
)

print("\n------------------------------------------")

print(f"Sensor 1 (Y1): {freq_dom_1:.6f} Hz")
print(f"Erro Y1: {erro1:.3f}%")
print(f"Magnitude Y1: {mag_dom_1:.6f} m/s²")

print("\n------------------------------------------")

print(f"Sensor 2 (Y2): {freq_dom_2:.6f} Hz")
print(f"Erro Y2: {erro2:.3f}%")
print(f"Magnitude Y2: {mag_dom_2:.6f} m/s²")

print("\n------------------------------------------")

print(f"Sensor 3 (Y3): {freq_dom_3:.6f} Hz")
print(f"Erro Y3: {erro3:.3f}%")
print(f"Magnitude Y3: {mag_dom_3:.6f} m/s²")

print("\n------------------------------------------")

print(
    f"Frequência média dos três sensores: "
    f"{freq_media_fft:.6f} Hz"
)

print(
    f"Erro da frequência média: "
    f"{erro_freq_media:.3f}%"
)

print("==========================================")

# ============================================================
# 17. TEXTO INFORMATIVO DAS FIGURAS
# ============================================================

texto_info = (

    f"RPM tacômetro = {rpm_tacometro:.2f} RPM\n"
    f"Frequência mecânica = {freq_mecanica:.4f} Hz\n"
    f"\n"

    f"Sensor 1 (Y1)\n"
    f"FFT = {freq_dom_1:.4f} Hz\n"
    f"Erro = {erro1:.2f}%\n"
    f"Magnitude = {mag_dom_1:.5f} m/s²\n"
    f"\n"

    f"Sensor 2 (Y2)\n"
    f"FFT = {freq_dom_2:.4f} Hz\n"
    f"Erro = {erro2:.2f}%\n"
    f"Magnitude = {mag_dom_2:.5f} m/s²\n"
    f"\n"

    f"Sensor 3 (Y3)\n"
    f"FFT = {freq_dom_3:.4f} Hz\n"
    f"Erro = {erro3:.2f}%\n"
    f"Magnitude = {mag_dom_3:.5f} m/s²\n"
    f"\n"

    f"Média FFT = {freq_media_fft:.4f} Hz\n"
    f"Erro da frequência média = {erro_freq_media:.2f}%"
)

# ============================================================
# 18. FUNÇÃO PARA REPRESENTAÇÃO GRÁFICA
# ============================================================

def gerar_figura(titulo, sufixo, limite_x=None):

    """
    Gera e exporta os espectros dos três sensores.

    Permite representar o espectro completo ou
    restringir a faixa de visualização.
    """

    fig, ax = plt.subplots(
        figsize=(14, 8)
    )

    # Espessura das curvas conforme o gráfico original.
    largura = 1.2 if limite_x is None else 1.3

    # Sensor 1 - Verde.
    ax.plot(
        f1,
        FFT1,
        color="green",
        label="Sensor 1 (Y1)",
        linewidth=largura
    )

    # Sensor 2 - Azul.
    ax.plot(
        f2,
        FFT2,
        color="blue",
        label="Sensor 2 (Y2)",
        linewidth=largura
    )

    # Sensor 3 - Vermelho.
    ax.plot(
        f3,
        FFT3,
        color="red",
        label="Sensor 3 (Y3)",
        linewidth=largura
    )

    # Frequência mecânica de referência.
    ax.axvline(
        freq_mecanica,
        color="black",
        linestyle="--",
        linewidth=1.5,
        label=f"Referência = {freq_mecanica:.4f} Hz"
    )

    # Limitação da faixa de visualização, quando definida.
    if limite_x is not None:

        ax.set_xlim(
            limite_x[0],
            limite_x[1]
        )

    # Configuração dos eixos.
    ax.set_xlabel("Frequência (Hz)")
    ax.set_ylabel("Magnitude (m/s²)")
    ax.set_title(titulo)

    ax.legend()
    ax.grid(True)

    # Caixa de informações experimentais.
    ax.text(
        0.98,
        0.97,
        texto_info,
        transform=ax.transAxes,
        fontsize=9.5,
        verticalalignment="top",
        horizontalalignment="right",
        bbox=dict(
            facecolor="white",
            alpha=0.9,
            edgecolor="black"
        )
    )

    fig.tight_layout()

    # Identificação do arquivo de entrada.
    nome_base = os.path.splitext(
        os.path.basename(arquivo)
    )[0]

    # Caminho de saída da figura.
    arquivo_figura = os.path.join(
        pasta_saida,
        f"{nome_base}_{sufixo}.png"
    )

    # Exportação em alta resolução.
    fig.savefig(
        arquivo_figura,
        dpi=300,
        bbox_inches="tight"
    )

    print(
        f"\nFigura salva em:\n"
        f"{arquivo_figura}"
    )

    plt.show()

# ============================================================
# 19. FIGURA DO ESPECTRO COMPLETO
# ============================================================

gerar_figura(
    titulo=(
        f"Espectro de frequência – "
        f"{rpm_tacometro:.1f} RPM"
    ),
    sufixo="FFT_completa"
)

# ============================================================
# 20. FIGURA DO ESPECTRO AMPLIADO DE 0 A 20 Hz
# ============================================================

gerar_figura(
    titulo=(
        f"Espectro de frequência – "
        f"0 a 20 Hz – {rpm_tacometro:.1f} RPM"
    ),
    sufixo="FFT_0_20Hz",
    limite_x=(0, 20)
)

# ============================================================
# 21. FINALIZAÇÃO
# ============================================================

print("\n==========================================")
print("PROCESSAMENTO FFT CONCLUÍDO")
print("==========================================")
