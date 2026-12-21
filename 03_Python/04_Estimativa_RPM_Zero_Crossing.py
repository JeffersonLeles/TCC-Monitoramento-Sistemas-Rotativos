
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

Finalidade:
Estimativa da velocidade de rotação de sistemas rotativos
pelo método Zero Crossing, utilizando o sinal de aceleração
Y1 adquirido pela plataforma embarcada.

Funcionalidades:
- Leitura dos registros experimentais.
- Utilização da referência temporal do ESP32-S3.
- Filtragem digital recursiva de primeira ordem.
- Remoção da componente contínua.
- Identificação dos cruzamentos ascendentes por zero.
- Interpolação linear dos instantes de cruzamento.
- Determinação dos períodos de oscilação.
- Estimativa da velocidade de rotação.
- Caracterização estatística dos resultados.
- Comparação com a velocidade medida pelo tacômetro.
- Representação gráfica e exportação das figuras.

Nota:
Versão acadêmica revisada após a defesa do TCC.

Os procedimentos matemáticos originais foram preservados,
incluindo o coeficiente de filtragem, a inicialização
do filtro, a remoção da componente contínua e a
interpolação linear dos cruzamentos por zero.

A estimativa pressupõe um ciclo completo do sinal
de aceleração por revolução do eixo.

============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# =====================================================
# 1. CONFIGURAÇÃO DO ENSAIO EXPERIMENTAL
# =====================================================

# Rotação nominal configurada no inversor.
rpm_nominal = 30

# Rotação medida experimentalmente pelo tacômetro.
rpm_tacometro = 32

# Arquivo CSV correspondente ao ensaio.
arquivo = f"DADOS_COMPLETO_{rpm_nominal}RPM.csv"

# Pasta de armazenamento das figuras.
pasta_saida = "resultados_zero_crossing"

os.makedirs(
    pasta_saida,
    exist_ok=True
)

if not np.isfinite(rpm_tacometro) or rpm_tacometro <= 0:
    raise ValueError(
        "A rotação de referência deve ser positiva."
    )

# =====================================================
# 2. LEITURA DO ARQUIVO CSV
# =====================================================

df = pd.read_csv(
    arquivo,
    sep=";",
    decimal=","
)

# Verificação das colunas necessárias.
colunas_necessarias = [
    "tESP32",
    "Y1"
]

for coluna in colunas_necessarias:

    if coluna not in df.columns:

        raise ValueError(
            f"A coluna '{coluna}' não foi encontrada."
        )

# =====================================================
# 3. REFERÊNCIA TEMPORAL DO ESP32-S3
# =====================================================

t = df["tESP32"].to_numpy(dtype=float)

if len(t) < 2:

    raise ValueError(
        "Quantidade insuficiente de registros."
    )

if not np.all(np.isfinite(t)):

    raise ValueError(
        "Existem registros temporais inválidos."
    )

# Normalização da referência temporal.
t = t - t[0]

# Conversão de milissegundos para segundos.
t = t / 1000.0

# Intervalos temporais entre registros consecutivos.
dt = np.diff(t)

if np.any(dt <= 0):

    raise ValueError(
        "Existem timestamps repetidos ou fora de ordem."
    )

# Intervalo temporal médio.
dt_medio = np.mean(dt)

# Frequência efetiva dos registros.
fs = 1 / dt_medio

# =====================================================
# 4. LEITURA DO SINAL DE ACELERAÇÃO Y1
# =====================================================

# Componente do eixo Y do primeiro acelerômetro.
# Unidade de medida: m/s².

Y = df["Y1"].to_numpy(dtype=float)

if not np.all(np.isfinite(Y)):

    raise ValueError(
        "O sinal Y1 contém valores inválidos."
    )

# =====================================================
# 5. FILTRO DIGITAL RECURSIVO DE PRIMEIRA ORDEM
# =====================================================

# Coeficiente de filtragem utilizado nos experimentos.
alpha = 0.2

# Inicialização do vetor do sinal filtrado.
Yf = np.zeros_like(Y, dtype=float)

# Condição inicial original do filtro.
Yf[0] = Y[0]

# Equação do filtro:
#
# Yf[n] = alpha * Y[n] + (1 - alpha) * Yf[n-1]
#
# Para alpha = 0.2:
#
# Yf[n] = 0.2 * Y[n] + 0.8 * Yf[n-1]

for i in range(1, len(Y)):

    Yf[i] = (
        alpha * Y[i]
        + (1 - alpha) * Yf[i-1]
    )

# =====================================================
# 6. REMOÇÃO DA COMPONENTE CONTÍNUA
# =====================================================

# Determinação do valor médio do sinal filtrado.
offset = np.mean(Yf)

# Sinal filtrado e centralizado.
Yc = Yf - offset

# =====================================================
# 7. CARACTERIZAÇÃO DO SINAL
# =====================================================

print("\n" + "=" * 55)
print("CARACTERIZAÇÃO DO SINAL Y1")
print("=" * 55)

print(f"Arquivo: {arquivo}")
print(f"Rotação nominal: {rpm_nominal} RPM")
print(f"Rotação medida: {rpm_tacometro} RPM")

print(f"Quantidade de registros: {len(Y)}")
print(f"Intervalo médio: {dt_medio * 1000:.4f} ms")
print(f"Frequência efetiva dos registros: {fs:.4f} Hz")

print("\nSINAL ORIGINAL")

print(f"Valor mínimo: {np.min(Y):.4f} m/s²")
print(f"Valor máximo: {np.max(Y):.4f} m/s²")
print(f"Valor médio: {np.mean(Y):.4f} m/s²")

print("\nSINAL FILTRADO")

print(f"Valor mínimo: {np.min(Yf):.4f} m/s²")
print(f"Valor máximo: {np.max(Yf):.4f} m/s²")
print(f"Valor médio: {np.mean(Yf):.4f} m/s²")

print("\nSINAL CENTRALIZADO")

print(f"Offset removido: {offset:.4f} m/s²")
print(f"Valor mínimo: {np.min(Yc):.4f} m/s²")
print(f"Valor máximo: {np.max(Yc):.4f} m/s²")
print(f"Valor médio: {np.mean(Yc):.4f} m/s²")

# =====================================================
# 8. IDENTIFICAÇÃO DOS CRUZAMENTOS POR ZERO
# =====================================================

tempos_cross = []
indices_cross = []

for i in range(1, len(Yc)):

    # Identificação do cruzamento ascendente.
    if Yc[i-1] < 0 and Yc[i] >= 0:

        # Interpolação linear do instante de cruzamento.
        #
        # tc = t[i-1] -
        #      Yc[i-1] * (t[i] - t[i-1])
        #      / (Yc[i] - Yc[i-1])

        tc = t[i-1] - (
            Yc[i-1] * (t[i] - t[i-1])
            / (Yc[i] - Yc[i-1])
        )

        tempos_cross.append(tc)
        indices_cross.append(i)

tempos_cross = np.array(tempos_cross)

indices_cross = np.array(
    indices_cross,
    dtype=int
)

print("\n" + "=" * 55)
print("ANÁLISE ZERO CROSSING")
print("=" * 55)

print(
    f"Cruzamentos encontrados: "
    f"{len(tempos_cross)}"
)

# Verificação da quantidade mínima de cruzamentos.
if len(tempos_cross) < 2:

    plt.figure(figsize=(11, 5))

    plt.plot(
        t,
        Yc,
        label="Y1 centralizado"
    )

    plt.axhline(
        0,
        color="red",
        linestyle="--"
    )

    plt.xlabel("Tempo (s)")
    plt.ylabel("Aceleração (m/s²)")
    plt.title("Sinal sem cruzamentos suficientes")

    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    raise ValueError(
        "Não foram encontrados cruzamentos suficientes "
        "para estimar a velocidade de rotação."
    )

# =====================================================
# 9. CÁLCULO DOS PERÍODOS E VELOCIDADES
# =====================================================

# Períodos entre cruzamentos ascendentes consecutivos.
periodos = np.diff(tempos_cross)

if np.any(periodos <= 0):

    raise ValueError(
        "Foram encontrados períodos inválidos."
    )

# Velocidade de rotação correspondente a cada período.
rpm_inst = 60 / periodos

# Período médio.
T_medio = np.mean(periodos)

# Média aritmética das velocidades estimadas.
rpm_medio = np.mean(rpm_inst)

# Velocidade calculada pelo período médio.
rpm_periodo_medio = 60 / T_medio

# Frequência mecânica estimada pelo período médio.
freq_estimada = 1 / T_medio

# Desvio padrão populacional das velocidades estimadas.
desvio_rpm = np.std(rpm_inst)

# =====================================================
# 10. COMPARAÇÃO COM O TACÔMETRO
# =====================================================

# Informações complementares à implementação original.

freq_referencia = rpm_tacometro / 60.0

# Erro percentual da média dos RPM individuais.
erro_rpm_medio = (
    abs(rpm_medio - rpm_tacometro)
    / rpm_tacometro
) * 100.0

# Erro percentual do RPM obtido pelo período médio.
erro_rpm_periodo = (
    abs(rpm_periodo_medio - rpm_tacometro)
    / rpm_tacometro
) * 100.0

# =====================================================
# 11. APRESENTAÇÃO DOS RESULTADOS
# =====================================================

print(f"Quantidade de períodos: {len(periodos)}")
print(f"Período médio: {T_medio:.6f} s")
print(f"Frequência estimada: {freq_estimada:.4f} Hz")

print(f"RPM mínimo: {np.min(rpm_inst):.2f}")
print(f"RPM máximo: {np.max(rpm_inst):.2f}")
print(f"RPM médio: {rpm_medio:.2f}")
print(f"RPM pelo período médio: {rpm_periodo_medio:.2f}")
print(f"Desvio padrão do RPM: {desvio_rpm:.4f}")

print("\nCOMPARAÇÃO COM O TACÔMETRO")

print(f"RPM de referência: {rpm_tacometro:.2f}")
print(f"Frequência de referência: {freq_referencia:.4f} Hz")

print(
    f"Erro do RPM médio: "
    f"{erro_rpm_medio:.3f}%"
)

print(
    f"Erro do RPM pelo período médio: "
    f"{erro_rpm_periodo:.3f}%"
)

# =====================================================
# 12. SELEÇÃO DE DOIS CRUZAMENTOS CONSECUTIVOS
# =====================================================

# Seleção do terceiro e quarto cruzamentos,
# quando disponíveis.
#
# Método original preservado.

k = min(2, len(tempos_cross) - 2)

i1 = indices_cross[k]
i2 = indices_cross[k+1]

t1 = tempos_cross[k]
t2 = tempos_cross[k+1]

# Período selecionado para representação gráfica.
T = t2 - t1

# RPM correspondente ao período selecionado.
rpm = 60 / T

print("\nPERÍODO SELECIONADO PARA A FIGURA")

print(f"t1 = {t1:.6f} s")
print(f"t2 = {t2:.6f} s")
print(f"T = {T:.6f} s")
print(f"RPM = {rpm:.2f}")

# =====================================================
# 13. SELEÇÃO DO TRECHO DO SINAL
# =====================================================

# Margem temporal de visualização em segundos.
margem = 0.20

inicio = np.searchsorted(
    t,
    t1 - margem
)

fim = np.searchsorted(
    t,
    t2 + margem,
    side="right"
)

# =====================================================
# 14. FUNÇÃO PARA EXPORTAÇÃO DAS FIGURAS
# =====================================================

def salvar_figura(nome):

    """
    Exporta a figura atual em formato PNG,
    com resolução de 300 DPI.
    """

    nome_arquivo = (
        f"{nome}_{rpm_nominal}RPM.png"
    )

    caminho = os.path.join(
        pasta_saida,
        nome_arquivo
    )

    plt.savefig(
        caminho,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"Figura salva: {caminho}")

# =====================================================
# 15. FIGURA 1 - SINAL ORIGINAL E FILTRADO
# =====================================================

plt.figure(figsize=(12, 6))

plt.plot(
    t,
    Y,
    linewidth=0.8,
    alpha=0.5,
    label="Y1 original"
)

plt.plot(
    t,
    Yf,
    linewidth=1.5,
    label="Y1 filtrado"
)

plt.axhline(
    0,
    color="red",
    linestyle="--",
    linewidth=1.2,
    label="Referência zero"
)

plt.axhline(
    offset,
    color="green",
    linestyle="--",
    linewidth=1.2,
    label=f"Valor médio = {offset:.4f} m/s²"
)

plt.xlabel("Tempo (s)")
plt.ylabel("Aceleração (m/s²)")

plt.title(
    "Sinal Y1 original e filtrado "
    "com identificação da componente contínua"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

salvar_figura(
    "Figura_01_Sinal_Original_Filtrado"
)

# =====================================================
# 16. FIGURA 2 - SINAL FILTRADO E CENTRALIZADO
# =====================================================

plt.figure(figsize=(12, 6))

plt.plot(
    t,
    Yc,
    linewidth=1.2,
    label="Y1 filtrado e centralizado"
)

plt.axhline(
    0,
    color="red",
    linestyle="--",
    linewidth=1.2,
    label="Referência zero"
)

plt.scatter(
    tempos_cross,
    np.zeros_like(tempos_cross),
    color="red",
    s=25,
    zorder=5,
    label="Cruzamentos ascendentes"
)

plt.xlabel("Tempo (s)")
plt.ylabel("Aceleração (m/s²)")

plt.title(
    "Sinal Y1 após remoção da componente contínua"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

salvar_figura(
    "Figura_02_Sinal_Centralizado"
)

# =====================================================
# 17. FIGURA 3 - IDENTIFICAÇÃO DO PERÍODO
# =====================================================

plt.figure(figsize=(11, 6))

plt.plot(
    t[inicio:fim],
    Yc[inicio:fim],
    linewidth=1.5,
    label="Y1 filtrado e centralizado"
)

# Referência zero.
plt.axhline(
    0,
    color="black",
    linestyle="--",
    linewidth=1.2,
    label="Referência zero"
)

# Cruzamentos interpolados.
plt.scatter(
    [t1, t2],
    [0, 0],
    color="red",
    s=70,
    zorder=5,
    label="Cruzamentos por zero"
)

# Linhas verticais dos cruzamentos.
plt.axvline(
    t1,
    linestyle=":",
    linewidth=1,
    color="gray"
)

plt.axvline(
    t2,
    linestyle=":",
    linewidth=1,
    color="gray"
)

# =====================================================
# 18. IDENTIFICAÇÃO DOS INSTANTES t1 E t2
# =====================================================

y_max = np.max(Yc[inicio:fim])

plt.annotate(
    r"$t_1$",
    xy=(t1, 0),
    xytext=(t1, y_max * 0.65),
    arrowprops=dict(arrowstyle="->"),
    fontsize=12
)

plt.annotate(
    r"$t_2$",
    xy=(t2, 0),
    xytext=(t2, y_max * 0.65),
    arrowprops=dict(arrowstyle="->"),
    fontsize=12
)

# =====================================================
# 19. REPRESENTAÇÃO DO PERÍODO
# =====================================================

y_texto = np.min(Yc[inicio:fim]) * 0.75

plt.annotate(
    "",
    xy=(t1, y_texto),
    xytext=(t2, y_texto),
    arrowprops=dict(
        arrowstyle="<->",
        linewidth=1.5
    )
)

plt.text(
    (t1 + t2) / 2,
    y_texto,
    f"T = {T:.4f} s",
    ha="center",
    va="bottom",
    fontsize=11
)

# =====================================================
# 20. INFORMAÇÕES DO RPM NA FIGURA
# =====================================================

texto = (
    f"T = {T:.4f} s\n"
    f"RPM = {rpm:.2f}"
)

plt.text(
    0.02,
    0.95,
    texto,
    transform=plt.gca().transAxes,
    verticalalignment="top",
    bbox=dict(
        facecolor="white",
        edgecolor="gray",
        alpha=0.9
    )
)

plt.xlabel("Tempo (s)")
plt.ylabel("Aceleração (m/s²)")

plt.title(
    "Identificação dos cruzamentos por zero "
    "no sinal Y1 centralizado"
)

plt.legend(loc="upper right")
plt.grid(True)
plt.tight_layout()

salvar_figura(
    "Figura_03_Identificacao_Periodo"
)

# =====================================================
# 21. FIGURA 4 - VELOCIDADE DE ROTAÇÃO ESTIMADA
# =====================================================

plt.figure(figsize=(12, 5))

plt.plot(
    tempos_cross[1:],
    rpm_inst,
    marker="o",
    markersize=3,
    linewidth=1.2,
    label="RPM estimado"
)

# Média das velocidades estimadas.
plt.axhline(
    rpm_medio,
    color="red",
    linestyle="--",
    label=f"RPM médio = {rpm_medio:.2f}"
)

plt.xlabel("Tempo (s)")
plt.ylabel("Velocidade de rotação (RPM)")

plt.title(
    "Velocidade de rotação estimada pelo Zero Crossing"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

salvar_figura(
    "Figura_04_Velocidade_Estimada"
)

# =====================================================
# 22. FINALIZAÇÃO
# =====================================================

print("\n" + "=" * 55)
print("PROCESSAMENTO ZERO CROSSING CONCLUÍDO")
print("=" * 55)

# Exibição das quatro figuras.
plt.show()
