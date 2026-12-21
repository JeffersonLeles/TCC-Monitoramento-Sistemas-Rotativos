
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
Caracterização temporal dos registros de aceleração
obtidos experimentalmente pela plataforma embarcada
baseada no ESP32-S3 e em três acelerômetros ADXL345.

Funcionalidades:
- Leitura dos registros temporais do ESP32-S3.
- Determinação dos intervalos entre registros consecutivos.
- Cálculo da frequência instantânea dos registros.
- Cálculo da média das frequências instantâneas.
- Cálculo complementar da frequência efetiva dos registros.
- Representação gráfica da frequência.
- Exportação da figura em alta resolução.

Nota:
Versão acadêmica revisada após a defesa do TCC.

O método original de cálculo da média das frequências
instantâneas foi preservado para manter a rastreabilidade
dos resultados experimentais.

============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =====================================================
# CONFIGURAÇÃO DO ENSAIO EXPERIMENTAL
# =====================================================

# Rotação nominal do ensaio.
rpm_nominal = 30

# Rotação medida pelo tacômetro.
rpm_medido = 32

# Arquivo CSV correspondente ao ensaio selecionado.
arquivo = f"DADOS_COMPLETO_{rpm_nominal}RPM.csv"

# =====================================================
# LEITURA DO ARQUIVO CSV
# =====================================================

# Separador de campos: ponto e vírgula.
# Separador decimal: vírgula.

df = pd.read_csv(
    arquivo,
    sep=";",
    decimal=","
)

# =====================================================
# REFERÊNCIA TEMPORAL DO ESP32-S3
# =====================================================

# Recuperação dos registros temporais em milissegundos.
t = df["tESP32"].to_numpy(dtype=float)

# Verificação da quantidade mínima de registros.
if len(t) < 2:
    raise ValueError(
        "São necessários pelo menos dois registros temporais."
    )

# Verificação da validade dos registros temporais.
if not np.all(np.isfinite(t)):
    raise ValueError(
        "Foram encontrados registros temporais inválidos."
    )

# Ajuste da referência temporal para iniciar em zero.
t = t - t[0]

# Conversão de milissegundos para segundos.
t = t / 1000.0

# =====================================================
# INTERVALOS TEMPORAIS ENTRE REGISTROS
# =====================================================

# Equação:
# dt[i] = t[i] - t[i-1]

dt = np.diff(t)

# Verificação de intervalos nulos ou negativos.
# Evita divisões por zero e frequências inconsistentes.

if np.any(dt <= 0):
    raise ValueError(
        "Foram encontrados intervalos temporais "
        "nulos ou negativos. Verifique o arquivo CSV."
    )

# Intervalo temporal médio, em segundos.
dt_medio = np.mean(dt)

# =====================================================
# FREQUÊNCIA INSTANTÂNEA DOS REGISTROS
# =====================================================

# Equação:
# Fs_inst = 1 / dt

Fs_inst = 1 / dt

# =====================================================
# MÉDIA DAS FREQUÊNCIAS INSTANTÂNEAS
# =====================================================

# Método original utilizado no algoritmo experimental.
Fs_medio = np.mean(Fs_inst)

# =====================================================
# FREQUÊNCIA EFETIVA DOS REGISTROS
# =====================================================

# Informação complementar.
# Inverso do intervalo temporal médio.
Fs_efetiva = 1 / dt_medio

# =====================================================
# RESULTADOS NUMÉRICOS
# =====================================================

print("=" * 55)
print("CARACTERIZAÇÃO TEMPORAL DOS REGISTROS")
print("=" * 55)

print(f"Arquivo analisado: {arquivo}")
print(f"Rotação nominal: {rpm_nominal} RPM")
print(f"Rotação medida: {rpm_medido} RPM")

print(f"Quantidade de registros: {len(t)}")
print(f"Quantidade de intervalos: {len(dt)}")
print(f"Duração dos registros: {t[-1]:.3f} s")

print(f"Intervalo mínimo: {np.min(dt)*1000:.3f} ms")
print(f"Intervalo máximo: {np.max(dt)*1000:.3f} ms")
print(f"Intervalo médio: {dt_medio*1000:.3f} ms")

print(f"Frequência instantânea mínima: {np.min(Fs_inst):.2f} Hz")
print(f"Frequência instantânea máxima: {np.max(Fs_inst):.2f} Hz")

print(f"Média das frequências instantâneas: {Fs_medio:.2f} Hz")
print(f"Frequência efetiva dos registros: {Fs_efetiva:.2f} Hz")

print("=" * 55)

# =====================================================
# REPRESENTAÇÃO GRÁFICA
# =====================================================

plt.figure(figsize=(10, 5))

# Frequência instantânea dos registros.
plt.plot(
    Fs_inst,
    linewidth=0.8,
    label="Frequência instantânea"
)

# Linha horizontal correspondente à média das
# frequências instantâneas.
plt.axhline(
    Fs_medio,
    linestyle="--",
    linewidth=1.5,
    label=f"Frequência média = {Fs_medio:.2f} Hz"
)

# =====================================================
# CONFIGURAÇÃO DOS EIXOS
# =====================================================

plt.title(
    f"Frequência dos registros – Ensaio a {rpm_medido} RPM"
)

plt.xlabel("Índice do intervalo entre registros")
plt.ylabel("Frequência (Hz)")

plt.legend()
plt.grid(True)

plt.tight_layout()

# =====================================================
# EXPORTAÇÃO DA FIGURA
# =====================================================

# Nome da figura associado à rotação medida.
nome_figura = f"Figura_Frequencia_{rpm_medido}RPM.png"

plt.savefig(
    nome_figura,
    dpi=300,
    bbox_inches="tight"
)

# Exibição da figura.
plt.show()
