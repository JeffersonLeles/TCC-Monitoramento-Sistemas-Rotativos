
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
- Biblioteca Matplotlib

Finalidade:
Representação gráfica e caracterização temporal dos sinais
de aceleração Y1, Y2 e Y3, obtidos experimentalmente pela
plataforma embarcada baseada no ESP32-S3 e em três
acelerômetros MEMS ADXL345.

Nota:
Versão acadêmica revisada após a defesa do TCC.

Foram padronizadas as identificações dos sensores,
as unidades de medida e os parâmetros de identificação
dos ensaios experimentais.

============================================================
"""

import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# CONFIGURAÇÃO DO ENSAIO EXPERIMENTAL
# =====================================================

# Rotação nominal do ensaio, em RPM.
rpm_nominal = 30

# Rotação medida pelo tacômetro, em RPM.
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
# REFERÊNCIA TEMPORAL
# =====================================================

# Recuperação dos registros temporais do ESP32-S3.
# Os valores armazenados no CSV estão em milissegundos.

t = df["tESP32"].values

# Ajuste da referência temporal para iniciar em zero.
t = t - t[0]

# Conversão de milissegundos para segundos.
t = t / 1000.0

# =====================================================
# SINAIS DOS TRÊS ACELERÔMETROS
# =====================================================

# Componentes de aceleração do eixo Y.
# Unidade de medida: m/s².

Y1 = df["Y1"].values
Y2 = df["Y2"].values
Y3 = df["Y3"].values

# =====================================================
# REPRESENTAÇÃO GRÁFICA
# =====================================================

plt.figure(figsize=(11, 6))

# Acelerômetro 1 - Verde.
plt.plot(
    t,
    Y1,
    color="green",
    label="Y1 - Sensor 1",
    linewidth=1.0
)

# Acelerômetro 2 - Azul.
plt.plot(
    t,
    Y2,
    color="blue",
    label="Y2 - Sensor 2",
    linewidth=1.0
)

# Acelerômetro 3 - Vermelho.
plt.plot(
    t,
    Y3,
    color="red",
    label="Y3 - Sensor 3",
    linewidth=1.0
)

# =====================================================
# CONFIGURAÇÃO DOS EIXOS
# =====================================================

plt.xlabel("Tempo (s)")
plt.ylabel("Aceleração (m/s²)")

plt.title(
    f"Sinais de aceleração Y1, Y2 e Y3 – "
    f"Ensaio a {rpm_medido} RPM"
)

# Identificação dos sinais.
plt.legend()

# Grade de referência.
plt.grid(True)

# Ajuste automático dos elementos gráficos.
plt.tight_layout()

# =====================================================
# EXPORTAÇÃO DA FIGURA
# =====================================================

# Nome da figura associado à rotação medida.
nome_figura = f"Figura_Sinais_{rpm_medido}RPM.png"

# Exportação em alta resolução.
plt.savefig(
    nome_figura,
    dpi=300,
    bbox_inches="tight"
)

# Exibição da figura.
plt.show()
