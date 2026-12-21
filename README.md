
# Desenvolvimento de uma plataforma embarcada para aquisição e transmissão sem fio de sinais de aceleração aplicada ao monitoramento de sistemas rotativos

## 1. Identificação acadêmica

| Informação | Descrição |
|---|---|
| Trabalho | Trabalho de Conclusão de Curso (TCC) |
| Autor | Jefferson Jese de Arruda Botelho Leles |
| Orientador | Prof. Dr. Alberto Willian Mascarenhas |
| Instituição | Instituto Federal de Educação, Ciência e Tecnologia de Mato Grosso (IFMT) |
| Campus | Cuiabá – Cel. Octayde Jorge da Silva |
| Curso | Engenharia de Controle e Automação |
| Ano | 2026 |

---

## 2. Apresentação do projeto

Este repositório apresenta os códigos-fonte e a documentação
técnica referentes ao desenvolvimento de uma plataforma
embarcada destinada à aquisição, transmissão sem fio e
processamento de sinais de aceleração aplicados ao
monitoramento de sistemas rotativos.

A plataforma foi desenvolvida utilizando um microcontrolador
ESP32-S3 integrado a três acelerômetros digitais ADXL345,
com comunicação por meio do barramento SPI.

Os registros de aceleração são transmitidos por uma rede
Wi-Fi, utilizando o protocolo UDP, para uma aplicação
computacional desenvolvida no ambiente Processing.

A aplicação realiza a recepção, visualização e armazenamento
dos registros experimentais em arquivos CSV, permitindo
o processamento posterior dos sinais por algoritmos
desenvolvidos em Python.

O projeto integra conhecimentos relacionados a sistemas
embarcados, instrumentação, comunicação digital, processamento
de sinais e monitoramento de sistemas rotativos.

---

## 3. Objetivos do projeto

### 3.1. Objetivo geral

Desenvolver uma plataforma embarcada para aquisição e
transmissão sem fio de sinais de aceleração, aplicada
ao monitoramento de sistemas rotativos.

### 3.2. Objetivos específicos

- Implementar uma plataforma embarcada baseada no ESP32-S3.
- Integrar três acelerômetros digitais ADXL345.
- Implementar a comunicação com os sensores por meio do
  barramento SPI.
- Realizar a transmissão sem fio dos registros utilizando
  Wi-Fi e UDP.
- Desenvolver uma aplicação computacional para recepção,
  visualização e armazenamento dos registros.
- Caracterizar os sinais de aceleração adquiridos.
- Caracterizar temporalmente os registros experimentais.
- Realizar a análise espectral dos sinais por meio da FFT.
- Estimar a velocidade de rotação pelo método Zero Crossing.
- Estimar referências angulares dos acelerômetros a partir
  dos registros experimentais e das relações geométricas
  nominais do sistema rotativo.

---

## 4. Arquitetura da plataforma

A arquitetura funcional da plataforma é composta pelas
seguintes etapas:

```mermaid
flowchart TD
    S1["ADXL345 - Sensor 1"]
    S2["ADXL345 - Sensor 2"]
    S3["ADXL345 - Sensor 3"]

    S1 -->|SPI| ESP["ESP32-S3"]
    S2 -->|SPI| ESP
    S3 -->|SPI| ESP

    ESP -->|Wi-Fi / UDP| PROC["Processing"]

    PROC --> VIS["Visualização dos sinais"]
    PROC --> CSV["Armazenamento em CSV"]

    CSV --> PY["Processamento em Python"]

    PY --> A["Caracterização dos sinais"]
    PY --> B["Caracterização temporal"]
    PY --> C["Análise espectral - FFT"]
    PY --> D["Estimativa de RPM - Zero Crossing"]
    PY --> E["Estimativa da posição angular"]
```

---

## 5. Componentes de hardware

| Componente | Quantidade | Função |
|---|---:|---|
| ESP32-S3 | 1 | Aquisição, processamento embarcado e transmissão |
| ADXL345 | 3 | Aquisição triaxial dos sinais de aceleração |
| Motor elétrico | 1 | Sistema rotativo utilizado nos ensaios |
| Inversor de frequência | 1 | Controle da velocidade de rotação |
| Tacômetro | 1 | Referência experimental da velocidade de rotação |
| Computador | 1 | Recepção, armazenamento e processamento dos registros |

### 5.1. Configuração dos acelerômetros

| Parâmetro | Configuração |
|---|---|
| Modelo | ADXL345 |
| Quantidade de eixos por sensor | 3 |
| Interface de comunicação | SPI |
| Faixa de medição configurada | ±16 g |
| Modo de resolução | Full Resolution |
| Taxa interna de saída configurada | 3200 Hz |
| Frequência do barramento SPI | 5 MHz |
| Separação angular nominal | 120 graus |

A taxa interna de saída configurada nos acelerômetros
não corresponde necessariamente à frequência efetiva
dos registros transmitidos e armazenados.

A faixa configurada nos sensores também deve ser
distinguida da faixa representável pelo formato
numérico utilizado na transmissão.

---

## 6. Tecnologias utilizadas

### 6.1. Sistemas embarcados

- ESP32-S3.
- Arduino IDE.
- Linguagem C/C++.
- FreeRTOS.
- Comunicação SPI.
- Comunicação Wi-Fi.
- Protocolo UDP.

### 6.2. Aplicação computacional

- Processing 4.4.6.
- Linguagem Java, no modo Java do Processing.
- Biblioteca UDP (hypermedia.net).
- Visualização gráfica.
- Armazenamento em arquivos CSV.

### 6.3. Processamento de sinais

| Tecnologia | Versão |
|---|---|
| Python | 3.12.5 |
| Pandas | 3.0.5 |
| NumPy | 2.5.2 |
| Matplotlib | 3.11.1 |
| Ambiente de desenvolvimento | PyCharm |

As versões Python apresentadas correspondem ao ambiente
identificado durante a organização da versão acadêmica
revisada do projeto.

---

## 7. Organização do repositório

```text
TCC-Monitoramento-Sistemas-Rotativos/
|
|-- 01_Firmware_ESP32S3/
|   |-- ESP32S3_ADXL345/
|   |   |-- ESP32S3_ADXL345.ino
|   |-- README.md
|
|-- 02_Processing/
|   |-- Monitoramento_ADXL345/
|   |   |-- Monitoramento_ADXL345.pde
|   |-- README.md
|
|-- 03_Python/
|   |-- 01_Caracterizacao_Sinais.py
|   |-- 02_Analise_Temporal.py
|   |-- 03_Analise_Espectral_FFT.py
|   |-- 04_Estimativa_RPM_Zero_Crossing.py
|   |-- 05_Estimativa_Posicao_Angular.py
|   |-- requirements.txt
|   |-- README.md
|
|-- 04_Documentacao/
|   |-- README.md
|
|-- README.md
```

### 7.1. Diretórios principais

| Diretório | Descrição |
|---|---|
| [01_Firmware_ESP32S3](./01_Firmware_ESP32S3) | Firmware responsável pela aquisição e transmissão dos registros |
| [02_Processing](./02_Processing) | Aplicação de recepção, visualização e armazenamento |
| [03_Python](./03_Python) | Algoritmos de processamento e análise dos registros |
| [04_Documentacao](./04_Documentacao) | Documentação técnica e acadêmica complementar |

---

## 8. Funcionamento da plataforma

### 8.1. Aquisição dos sinais

Os três acelerômetros ADXL345 são conectados ao ESP32-S3
por meio do barramento SPI, utilizando sinais individuais
de seleção de dispositivos (Chip Select).

A aquisição dos registros ocorre sequencialmente,
permitindo a leitura dos três eixos de cada acelerômetro.

### 8.2. Transmissão dos registros

Os registros adquiridos são organizados em pacotes
binários de 22 bytes, contendo uma referência temporal
do ESP32-S3 e nove componentes de aceleração.

| Informação | Tipo de dado | Tamanho |
|---|---|---:|
| Timestamp do ESP32-S3 | uint32_t | 4 bytes |
| X1, Y1 e Z1 | int16_t | 6 bytes |
| X2, Y2 e Z2 | int16_t | 6 bytes |
| X3, Y3 e Z3 | int16_t | 6 bytes |
| Total | - | 22 bytes |

Os pacotes são transmitidos utilizando Wi-Fi e o
protocolo UDP, pela porta 3333.

### 8.3. Recepção e armazenamento

A aplicação desenvolvida no Processing realiza:

- Recepção dos pacotes UDP.
- Decodificação dos registros binários.
- Reconstrução dos valores de aceleração.
- Filtragem digital de primeira ordem dos sinais Y.
- Visualização gráfica dos sinais.
- Estimativa de RPM por Zero Crossing durante a aquisição.
- Armazenamento dos registros em arquivos CSV.

### 8.4. Processamento posterior

Os arquivos CSV são utilizados como entrada para os
algoritmos Python responsáveis pela caracterização
temporal, análise espectral, estimativa da velocidade
de rotação e reconstrução das referências angulares.

---

## 9. Algoritmos Python

| Algoritmo | Finalidade |
|---|---|
| 01_Caracterizacao_Sinais.py | Representação gráfica dos sinais Y1, Y2 e Y3 |
| 02_Analise_Temporal.py | Caracterização dos intervalos temporais e frequências dos registros |
| 03_Analise_Espectral_FFT.py | Identificação das componentes espectrais dominantes |
| 04_Estimativa_RPM_Zero_Crossing.py | Estimativa da velocidade de rotação |
| 05_Estimativa_Posicao_Angular.py | Reconstrução das referências angulares dos acelerômetros |

### 9.1. Filtragem digital

Os algoritmos que utilizam filtragem digital recursiva
de primeira ordem adotam a seguinte equação:

$$
y_f[n] = \alpha x[n] + (1-\alpha)y_f[n-1]
$$

O coeficiente de filtragem utilizado é:

$$
\alpha = 0.2
$$

### 9.2. Estimativa da velocidade de rotação

A velocidade de rotação é estimada a partir dos períodos
identificados entre cruzamentos ascendentes consecutivos
do sinal Y1 filtrado e centralizado.

$$
RPM_k = \frac{60}{T_k}
$$

A estimativa considera a hipótese de um ciclo completo
do sinal de aceleração por revolução do eixo.

### 9.3. Estimativa da posição angular

A reconstrução angular é realizada individualmente
para cada revolução identificada pelo Zero Crossing.

$$
\theta_{1,ac}(t) =
360k + 360\frac{t-t_k}{t_{k+1}-t_k}
$$

As referências angulares dos demais acelerômetros são
obtidas a partir dos deslocamentos geométricos nominais
de 120 e 240 graus.

$$
\theta_2 = (\theta_1+120)\bmod 360
$$

$$
\theta_3 = (\theta_1+240)\bmod 360
$$

Essas referências representam uma reconstrução angular
relativa, não constituindo uma medição independente
da posição angular absoluta dos três sensores.

---

## 10. Instalação e execução

### 10.1. Firmware ESP32-S3

1. Instalar a Arduino IDE.
2. Instalar o suporte às placas ESP32.
3. Abrir o arquivo ESP32S3_ADXL345.ino.
4. Configurar os parâmetros da rede Wi-Fi.
5. Configurar o endereço IP do computador receptor.
6. Selecionar a placa ESP32-S3 correspondente.
7. Compilar e realizar o carregamento do firmware.

### 10.2. Aplicação Processing

1. Instalar o Processing.
2. Instalar a biblioteca UDP (hypermedia.net).
3. Abrir o arquivo Monitoramento_ADXL345.pde.
4. Verificar a configuração da porta UDP 3333.
5. Executar a aplicação.
6. Iniciar a aquisição dos registros pelo ESP32-S3.

O computador e o ESP32-S3 devem possuir conectividade
de rede, e a porta UDP utilizada deve estar liberada
para a recepção dos registros.

### 10.3. Algoritmos Python

Instalar o Python 3.12.5 ou utilizar um ambiente
compatível previamente verificado.

Acessar o diretório dos algoritmos:

```bash
cd 03_Python
```

Instalar as dependências:

```bash
python -m pip install -r requirements.txt
```

Verificar as dependências instaladas:

```bash
python -m pip check
```

Disponibilizar os arquivos CSV experimentais no
diretório de trabalho e configurar o nome do arquivo
de entrada em cada algoritmo.

Exemplo de execução:

```bash
python 01_Caracterizacao_Sinais.py
```

Os demais algoritmos podem ser executados individualmente,
conforme a análise experimental desejada.

---

## 11. Metodologia experimental

Os ensaios foram realizados utilizando um sistema
rotativo acionado por motor elétrico e controlado
por inversor de frequência.

A velocidade de rotação foi verificada experimentalmente
por meio de um tacômetro.

Os registros adquiridos foram utilizados para:

- Caracterização dos sinais de aceleração.
- Avaliação dos intervalos temporais entre registros.
- Determinação das frequências dos registros.
- Análise espectral por FFT.
- Estimativa da velocidade de rotação.
- Reconstrução das referências angulares dos sensores.

---

## 12. Limitações técnicas e experimentais

A interpretação dos resultados deve considerar
as seguintes limitações:

- A leitura dos acelerômetros ocorre sequencialmente
  pelo barramento SPI, não caracterizando aquisição
  fisicamente simultânea dos três sensores.

- A frequência interna configurada nos acelerômetros
  não corresponde necessariamente à frequência efetiva
  dos registros armazenados.

- A representação das acelerações em variáveis int16_t,
  com fator de escala 1000, limita a faixa representável
  a aproximadamente -32,768 a +32,767 m/s².

- O protocolo UDP não garante a entrega, a ordenação
  ou a retransmissão dos pacotes.

- A análise por FFT utiliza uma frequência de amostragem
  estimada a partir dos intervalos temporais dos registros,
  considerando a aproximação de amostragem uniforme.

- A estimativa por Zero Crossing pressupõe a identificação
  de um ciclo do sinal por revolução do eixo.

- A reconstrução angular considera velocidade constante
  dentro de cada revolução identificada.

- As referências angulares dos sensores 2 e 3 são
  derivadas dos deslocamentos geométricos nominais.

- A estimativa angular não constitui uma medição
  independente da posição angular absoluta do eixo.

---

## 13. Reprodutibilidade computacional

Os códigos disponibilizados neste repositório correspondem
à versão acadêmica revisada após a defesa do Trabalho
de Conclusão de Curso.

A organização e a documentação dos códigos foram
aprimoradas com o objetivo de facilitar sua compreensão,
manutenção e utilização acadêmica.

As adequações realizadas devem ser consideradas na
comparação com os arquivos e resultados experimentais
originais.

O arquivo requirements.txt identifica as dependências
diretas do ambiente Python utilizado na revisão.

---

## 14. Referenciamento acadêmico

LELES, Jefferson Jese de Arruda Botelho.

Desenvolvimento de uma plataforma embarcada para aquisição
e transmissão sem fio de sinais de aceleração aplicada
ao monitoramento de sistemas rotativos.

Trabalho de Conclusão de Curso (Bacharelado em Engenharia
de Controle e Automação) – Instituto Federal de Educação,
Ciência e Tecnologia de Mato Grosso, Campus Cuiabá –
Cel. Octayde Jorge da Silva, Cuiabá, 2026.

Repositório:

https://github.com/JeffersonLeles/TCC-Monitoramento-Sistemas-Rotativos

---

## 15. Autoria e finalidade acadêmica

Projeto desenvolvido por Jefferson Jese de Arruda
Botelho Leles, sob orientação do Prof. Dr. Alberto
Willian Mascarenhas, no curso de Engenharia de Controle
e Automação do Instituto Federal de Mato Grosso (IFMT).

A disponibilização dos códigos-fonte tem como finalidade
documentar os procedimentos computacionais empregados
no desenvolvimento do Trabalho de Conclusão de Curso.

---

**IFMT – Engenharia de Controle e Automação – 2026**

