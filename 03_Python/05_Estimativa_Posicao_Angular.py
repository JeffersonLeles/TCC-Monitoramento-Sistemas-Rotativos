"""
TRABALHO DE CONCLUSÃO DE CURSO – TCC
Desenvolvimento de uma plataforma embarcada para aquisição e
transmissão sem fio de sinais de aceleração aplicada ao monitoramento
de sistemas rotativos.

Autor: Jefferson Jese de Arruda Botelho Leles
Orientador: Prof. Dr. Alberto Willian Mascarenhas
Instituição: IFMT – Campus Cuiabá – Cel. Octayde Jorge da Silva
Curso: Engenharia de Controle e Automação
Ano: 2026

Versão acadêmica revisada após a defesa.
Estimativa angular relativa por Zero Crossing de Y1, com interpolação
linear por revolução e deslocamentos geométricos nominais de 120 e 240
graus. Não constitui medição angular absoluta ou independente de Y2/Y3.
Preserva o método matemático original e suas hipóteses: um cruzamento
ascendente por revolução, sentido positivo convencionado e velocidade
constante dentro de cada intervalo. Processamento posterior à aquisição.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =====================================================
# 1. CONFIGURAÇÕES
# =====================================================

rpm_nominal = 30
arquivo = f"DADOS_COMPLETO_{rpm_nominal}RPM.csv"

# Separação dos resultados por ensaio, evitando sobrescrita entre ensaios.
pasta_saida = Path("resultados_posicao_angular") / f"{rpm_nominal}RPM"
pasta_saida.mkdir(parents=True, exist_ok=True)

alpha = 0.2

# Divisor para converter o timestamp em segundos
# Milissegundos: 1000.0
# Microssegundos: 1000000.0

divisor_tempo = 1000.0

# Quantidade de revoluções apresentadas nas figuras
numero_voltas = 5

# =====================================================
# 2. LEITURA DO ARQUIVO CSV
# =====================================================

df = pd.read_csv(
    arquivo,
    sep=";",
    decimal=","
)

# =====================================================
# 3. BASE TEMPORAL DO ESP32-S3
# =====================================================

for coluna in ("tESP32", "Y1", "Y2", "Y3"):
    if coluna not in df.columns:
        raise ValueError(f"Coluna obrigatória ausente: {coluna}")

if not 0 < alpha <= 1:
    raise ValueError("Alpha deve estar no intervalo (0, 1].")
if not np.isfinite(divisor_tempo) or divisor_tempo <= 0:
    raise ValueError("Divisor temporal deve ser positivo e finito.")
if not isinstance(numero_voltas, int) or numero_voltas < 1:
    raise ValueError("Número de voltas deve ser inteiro positivo.")

t = df["tESP32"].to_numpy(dtype=float)

if len(t) < 2 or not np.all(np.isfinite(t)):
    raise ValueError("Registros temporais insuficientes ou inválidos.")

t = (t - t[0]) / divisor_tempo

dt = np.diff(t)

if np.any(dt <= 0):
    raise ValueError(
        "Existem timestamps repetidos ou fora de ordem."
    )

dt_medio = np.mean(dt)

fs = 1 / dt_medio

# =====================================================
# 4. LEITURA DOS SINAIS DE ACELERAÇÃO
# =====================================================

Y1 = df["Y1"].to_numpy(dtype=float)
Y2 = df["Y2"].to_numpy(dtype=float)
Y3 = df["Y3"].to_numpy(dtype=float)

if not np.all(np.isfinite([Y1, Y2, Y3])):
    raise ValueError("Existem valores inválidos nos sinais.")

# =====================================================
# 5. FILTRO DIGITAL RECURSIVO DE PRIMEIRA ORDEM
# =====================================================

def filtrar(sinal, alpha):

    filtrado = np.zeros_like(sinal, dtype=float)

    filtrado[0] = sinal[0]

    for i in range(1, len(sinal)):

        filtrado[i] = (
            alpha * sinal[i]
            + (1 - alpha) * filtrado[i-1]
        )

    return filtrado


Y1f = filtrar(Y1, alpha)
Y2f = filtrar(Y2, alpha)
Y3f = filtrar(Y3, alpha)

# =====================================================
# 6. REMOÇÃO DA COMPONENTE CONTÍNUA (OFFSET)
# =====================================================

offset1 = np.mean(Y1f)
offset2 = np.mean(Y2f)
offset3 = np.mean(Y3f)

Y1c = Y1f - offset1
Y2c = Y2f - offset2
Y3c = Y3f - offset3

# =====================================================
# 7. IDENTIFICAÇÃO DOS CRUZAMENTOS POR ZERO
# =====================================================

tempos_cross = []

for i in range(1, len(Y1c)):

    # Identificação do cruzamento ascendente

    if Y1c[i-1] < 0 and Y1c[i] >= 0:

        # Interpolação linear do instante de cruzamento

        tc = t[i-1] - (
            Y1c[i-1] * (t[i] - t[i-1])
            / (Y1c[i] - Y1c[i-1])
        )

        tempos_cross.append(tc)

tempos_cross = np.array(tempos_cross)

if len(tempos_cross) < 2:

    raise ValueError(
        "Cruzamentos insuficientes para estimar "
        "a posição angular."
    )

# =====================================================
# 8. DETERMINAÇÃO DOS PERÍODOS E DO RPM
# =====================================================

periodos = np.diff(tempos_cross)

if not np.all(np.isfinite(periodos)) or np.any(periodos <= 0):
    raise ValueError("Períodos inválidos entre cruzamentos.")

rpm = 60 / periodos

T_medio = np.mean(periodos)

rpm_medio = np.mean(rpm)

# =====================================================
# 9. ESTIMATIVA DA POSIÇÃO ANGULAR ACUMULADA
# =====================================================

# Fora dos intervalos delimitados por cruzamentos, não há extrapolação.
theta1_acumulado = np.full(len(t), np.nan)

# Cada intervalo entre cruzamentos consecutivos
# corresponde a uma revolução estimada de 360 graus

for k in range(len(tempos_cross) - 1):

    t1 = tempos_cross[k]
    t2 = tempos_cross[k+1]

    T = t2 - t1

    mascara = (t >= t1) & (t < t2)

    theta1_acumulado[mascara] = (
        360.0 * k
        + 360.0 * (t[mascara] - t1) / T
    )

# =====================================================
# 10. REFERÊNCIAS ANGULARES DOS TRÊS SENSORES
# =====================================================

theta2_acumulado = theta1_acumulado + 120.0

theta3_acumulado = theta1_acumulado + 240.0

# =====================================================
# 11. POSIÇÕES ANGULARES ENTRE 0 E 360 GRAUS
# =====================================================

theta1 = np.mod(theta1_acumulado, 360.0)

theta2 = np.mod(theta2_acumulado, 360.0)

theta3 = np.mod(theta3_acumulado, 360.0)

# =====================================================
# 12. SELEÇÃO DO TRECHO PARA VISUALIZAÇÃO
# =====================================================

voltas_disponiveis = len(tempos_cross) - 1

voltas = min(numero_voltas, voltas_disponiveis)

tempo_inicial = tempos_cross[0]

tempo_final = tempos_cross[voltas]

trecho = (
    (t >= tempo_inicial)
    & (t < tempo_final)
    & np.isfinite(theta1_acumulado)
)

# Tempo relativo ao primeiro cruzamento

tempo_figura = t[trecho] - tempo_inicial

# =====================================================
# 13. IMPRESSÃO DOS RESULTADOS
# =====================================================

print("\n" + "=" * 60)
print("ESTIMATIVA DA POSICAO ANGULAR - ZERO CROSSING")
print("=" * 60)

print(f"Arquivo: {arquivo}")

print(f"Quantidade de registros: {len(t)}")

print(f"Intervalo temporal médio: {dt_medio * 1000:.4f} ms")

print(f"Frequência efetiva dos registros: {fs:.4f} Hz")

print("\nCOMPONENTES CONTÍNUAS REMOVIDAS")

print(f"Offset Y1: {offset1:.4f}")
print(f"Offset Y2: {offset2:.4f}")
print(f"Offset Y3: {offset3:.4f}")

print("\nRESULTADOS DO ZERO CROSSING")

print(f"Cruzamentos encontrados: {len(tempos_cross)}")

print(f"Revoluções identificadas: {voltas_disponiveis}")

print(f"Período médio: {T_medio:.6f} s")

print(f"Frequência estimada: {1 / T_medio:.4f} Hz")

print(f"RPM médio: {rpm_medio:.4f}")

print(f"RPM pelo período médio: {60 / T_medio:.4f}")

print(f"RPM mínimo: {np.min(rpm):.4f}")

print(f"RPM máximo: {np.max(rpm):.4f}")

print(f"Desvio padrão do RPM: {np.std(rpm):.4f}")

print("\nREFERÊNCIAS ANGULARES NOMINAIS")

print("Theta 1: referência de 0 graus")
print("Theta 2: deslocamento de 120 graus")
print("Theta 3: deslocamento de 240 graus")

print(f"Revoluções apresentadas nas figuras: {voltas}")

# =====================================================
# 14. FIGURA 1 - SINAIS DE ACELERAÇÃO
# =====================================================

plt.figure(figsize=(12, 6))

plt.plot(
    tempo_figura,
    Y1c[trecho],
    color="green",
    linewidth=1.5,
    label="Y1"
)

plt.plot(
    tempo_figura,
    Y2c[trecho],
    color="blue",
    linewidth=1.5,
    label="Y2"
)

plt.plot(
    tempo_figura,
    Y3c[trecho],
    color="red",
    linewidth=1.5,
    label="Y3"
)

plt.axhline(
    0,
    color="black",
    linestyle="--",
    linewidth=1
)

# Indicação dos cruzamentos ascendentes de Y1

plt.scatter(
    tempos_cross[:voltas+1] - tempo_inicial,
    np.zeros(voltas+1),
    color="black",
    s=40,
    zorder=5,
    label="Cruzamentos de Y1"
)

plt.xlabel("Tempo (s)")
plt.ylabel("Aceleração (m/s²)")

plt.title(
    "Sinais de aceleração filtrados e centralizados"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    pasta_saida / "Figura_1_Sinais_Aceleracao.png",
    dpi=300,
    bbox_inches="tight"
)

# =====================================================
# 15. FIGURA 2 - POSIÇÃO ANGULAR DE 0 A 360 GRAUS
# =====================================================

plt.figure(figsize=(12, 6))

# Função para evitar linhas artificiais
# nas transições de 360 para 0 graus

def separar_voltas(angulo):

    resultado = angulo.copy()

    saltos = np.where(
        np.abs(np.diff(resultado)) > 180
    )[0] + 1

    resultado[saltos] = np.nan

    return resultado


plt.plot(
    tempo_figura,
    separar_voltas(theta1[trecho]),
    color="green",
    linewidth=1.8,
    label=r"$\theta_1$"
)

plt.plot(
    tempo_figura,
    separar_voltas(theta2[trecho]),
    color="blue",
    linewidth=1.8,
    label=r"$\theta_2$"
)

plt.plot(
    tempo_figura,
    separar_voltas(theta3[trecho]),
    color="red",
    linewidth=1.8,
    label=r"$\theta_3$"
)

plt.xlabel("Tempo (s)")
plt.ylabel("Posição angular estimada (graus)")

plt.title(
    "Posições angulares estimadas pelo Zero Crossing"
)

plt.ylim(0, 360)

plt.yticks(
    np.arange(0, 361, 60)
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    pasta_saida / "Figura_2_Posicao_Angular.png",
    dpi=300,
    bbox_inches="tight"
)

# =====================================================
# 16. FIGURA 3 - POSIÇÃO ANGULAR ACUMULADA
# =====================================================

plt.figure(figsize=(12, 6))

plt.plot(
    tempo_figura,
    theta1_acumulado[trecho],
    color="green",
    linewidth=1.8,
    label=r"$\theta_1$"
)

plt.plot(
    tempo_figura,
    theta2_acumulado[trecho],
    color="blue",
    linewidth=1.8,
    label=r"$\theta_2$"
)

plt.plot(
    tempo_figura,
    theta3_acumulado[trecho],
    color="red",
    linewidth=1.8,
    label=r"$\theta_3$"
)

plt.xlabel("Tempo (s)")

plt.ylabel("Posição angular acumulada (graus)")

plt.title(
    "Evolução das referências angulares acumuladas"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    pasta_saida / "Figura_3_Posicao_Angular_Acumulada.png",
    dpi=300,
    bbox_inches="tight"
)

# =====================================================
# 17. FIGURA 4 - DESLOCAMENTOS ANGULARES NOMINAIS
# =====================================================

diferenca21 = np.mod(
    theta2 - theta1, 360.0
)

diferenca31 = np.mod(
    theta3 - theta1, 360.0
)

diferenca32 = np.mod(
    theta3 - theta2, 360.0
)

plt.figure(figsize=(12, 6))

plt.plot(
    tempo_figura,
    diferenca21[trecho],
    color="blue",
    linewidth=2,
    label=r"$\theta_2-\theta_1$"
)

plt.plot(
    tempo_figura,
    diferenca31[trecho],
    color="red",
    linewidth=2,
    label=r"$\theta_3-\theta_1$"
)

plt.plot(
    tempo_figura,
    diferenca32[trecho],
    color="green",
    linestyle="--",
    linewidth=1.5,
    label=r"$\theta_3-\theta_2$"
)

plt.xlabel("Tempo (s)")

plt.ylabel("Deslocamento angular nominal (graus)")

plt.title(
    "Relações angulares definidas geometricamente"
)

plt.ylim(0, 360)

plt.yticks(
    np.arange(0, 361, 60)
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    pasta_saida / "Figura_4_Relacoes_Angulares.png",
    dpi=300,
    bbox_inches="tight"
)

# =====================================================
# 18. EXPORTAÇÃO DOS RESULTADOS PARA CSV
# =====================================================

df_resultado = pd.DataFrame({

    "Tempo_s": t,

    "Y1_filtrado": Y1f,
    "Y2_filtrado": Y2f,
    "Y3_filtrado": Y3f,

    "Y1_centralizado": Y1c,
    "Y2_centralizado": Y2c,
    "Y3_centralizado": Y3c,

    "Theta1": theta1,
    "Theta2": theta2,
    "Theta3": theta3,

    "Theta1_acumulado": theta1_acumulado,
    "Theta2_acumulado": theta2_acumulado,
    "Theta3_acumulado": theta3_acumulado,

    "Diferenca_Theta2_Theta1": diferenca21,
    "Diferenca_Theta3_Theta1": diferenca31,
    "Diferenca_Theta3_Theta2": diferenca32

})

df_resultado.to_csv(
    pasta_saida / "RESULTADOS_POSICAO_ANGULAR.csv",
    sep=";",
    decimal=",",
    index=False,
    float_format="%.6f"
)

print("\nArquivo CSV de resultados gerado.")
print("Figuras salvas com resolução de 300 DPI.")
print(f"Diretório de saída: {pasta_saida.resolve()}")

# =====================================================
# 19. EXIBIÇÃO DAS FIGURAS
# =====================================================

plt.show()
