
/*
 * ============================================================
 * TRABALHO DE CONCLUSAO DE CURSO - TCC
 * ============================================================
 *
 * Titulo:
 * Desenvolvimento de uma plataforma embarcada para aquisicao
 * e transmissao sem fio de sinais de aceleracao aplicada
 * ao monitoramento de sistemas rotativos.
 *
 * Autor: Jefferson Jese de Arruda Botelho Leles
 * Orientador: Prof. Dr. Alberto Willian Mascarenhas
 * Instituicao: IFMT - Campus Cuiaba - Cel. Octayde Jorge da Silva
 * Curso: Engenharia de Controle e Automacao
 * Ano: 2026
 *
 * Ambiente de desenvolvimento:
 * - Processing 4.4.6
 * - Linguagem baseada em Java
 * - Biblioteca hypermedia.net
 *
 * Funcionalidades:
 * - Recepcao de dados via UDP.
 * - Decodificacao dos pacotes binarios de 22 bytes.
 * - Recepcao das nove componentes de aceleracao.
 * - Filtragem digital recursiva de primeira ordem.
 * - Visualizacao grafica dos sinais Y1, Y2 e Y3.
 * - Estimativa de RPM pelo metodo Zero Crossing.
 * - Armazenamento dos registros em arquivos CSV.
 *
 * Nota:
 * Versao academica simplificada apos a defesa do TCC.
 * A logica principal de recepcao, filtragem, visualizacao
 * e estimativa de RPM por Zero Crossing preservada.
 *
 * ============================================================
 */

import hypermedia.net.*;
import java.nio.*;
import java.io.*;
import java.text.SimpleDateFormat;
import java.util.Date;

// ================= CONFIGURACAO =================

// Comunicacao UDP.
UDP udp;
int port = 3333;

// Arquivo para armazenamento dos registros.
PrintWriter output;

// ================= BUFFER CIRCULAR =================

// Quantidade maxima de pontos por canal.
int maxPoints = 2000;

// Armazenamento dos sinais filtrados Y1, Y2 e Y3.
float[][] sensorData = new float[3][maxPoints];

int index = 0;

// ================= CONTROLE DA INTERFACE =================

boolean pausado = false;
int offsetView = 0;
float zoomY = 5.0;

// ================= FILTRAGEM DIGITAL =================

// Valores filtrados dos tres canais.
float Y1f = 0;
float Y2f = 0;
float Y3f = 0;

// Coeficiente do filtro recursivo de primeira ordem.
float alphaFiltro = 0.2;

// ================= RPM ZERO CROSSING =================

// Instante do ultimo cruzamento por zero.
float lastZeroTime = 0;

// Estado anterior do sinal Y1 filtrado.
boolean lastSignPositive = false;

// Velocidade de rotacao estimada.
float rpmZero = 0;

// ================= REFERENCIAS TEMPORAIS =================

// Identifica o recebimento do primeiro pacote valido.
boolean tempoInicialSet = false;

// Referencias temporais iniciais em microssegundos.
long tempoInicialPC = 0;
long tempoInicialESP = 0;

// ================= SETUP =================

void setup() {

  // Dimensoes da interface grafica.
  size(1300, 700);

  // Criacao do arquivo CSV.
  output = createWriter("DADOS_COMPLETO_3.csv");

  // Cabecalho contendo 13 campos.
  output.println(
    "DataHora;msPC;tESP32;" +
    "X1;Y1;Z1;" +
    "X2;Y2;Z2;" +
    "X3;Y3;Z3;" +
    "RPM_ZERO"
  );

  output.flush();

  // Inicializacao da comunicacao UDP.
  udp = new UDP(this, port);

  // Habilita a recepcao dos pacotes.
  udp.listen(true);
}

// ================= LOOP PRINCIPAL =================

void draw() {

  background(0);

  desenharGraficos();

  mostrarInformacoes();

  desenharLegenda();
}

// ================= RECEBIMENTO UDP =================

void receive(byte[] data) {

  // Interrompe o processamento durante a pausa.
  if (pausado) return;

  // Verifica o tamanho esperado do pacote binario.
  if (data.length != 22) return;

  // Interpretacao dos bytes recebidos.
  ByteBuffer bb = ByteBuffer.wrap(data);

  // Ordenacao dos bytes conforme o ESP32-S3.
  bb.order(ByteOrder.LITTLE_ENDIAN);

  // Timestamp de 32 bits sem sinal, em microssegundos.
  long tESP = bb.getInt() & 0xFFFFFFFFL;

  // Referencia temporal monotonicamente crescente do PC.
  // Apesar do nome msPC, o valor esta em microssegundos.
  long msPC = System.nanoTime() / 1000L;

  // Define as referencias temporais iniciais.
  if (!tempoInicialSet) {

    tempoInicialPC = msPC;
    tempoInicialESP = tESP;

    tempoInicialSet = true;
  }

  // ================= DECODIFICACAO =================

  // Recuperacao das nove componentes de aceleracao.
  float[] s = new float[9];

  for (int i = 0; i < 9; i++) {

    // Conversao dos inteiros recebidos para m/s².
    s[i] = bb.getShort() / 1000.0;
  }

  // Componentes do acelerometro 1.
  float X1 = s[0];
  float Y1 = s[1];
  float Z1 = s[2];

  // Componentes do acelerometro 2.
  float X2 = s[3];
  float Y2 = s[4];
  float Z2 = s[5];

  // Componentes do acelerometro 3.
  float X3 = s[6];
  float Y3 = s[7];
  float Z3 = s[8];

  // ================= FILTRAGEM DIGITAL =================

  /*
   * Filtro digital passa-baixa recursivo de primeira ordem.
   *
   * Equacao:
   *
   * yf[n] = alpha*x[n] + (1-alpha)*yf[n-1]
   *
   * Coeficiente alpha = 0,2.
   *
   * 20% da amostra atual.
   * 80% do valor filtrado anterior.
   */

  Y1f = alphaFiltro * Y1 + (1-alphaFiltro) * Y1f;

  Y2f = alphaFiltro * Y2 + (1-alphaFiltro) * Y2f;

  Y3f = alphaFiltro * Y3 + (1-alphaFiltro) * Y3f;

  // ================= BUFFER CIRCULAR =================

  // Armazenamento dos sinais filtrados para visualizacao.
  sensorData[0][index] = Y1f;
  sensorData[1][index] = Y2f;
  sensorData[2][index] = Y3f;

  // ================= RPM ZERO CROSSING =================

  /*
   * Estimativa da velocidade de rotacao utilizando Y1.
   *
   * Identifica a transicao do sinal filtrado de valores
   * negativos para valores iguais ou superiores a zero.
   *
   * T = intervalo entre cruzamentos consecutivos.
   *
   * f = 1/T
   *
   * RPM = 60/T
   *
   * O intervalo temporal e obtido pelo relogio do
   * Processing, por meio da funcao millis().
   */

  boolean signPositive = (Y1f >= 0);

  if (!lastSignPositive && signPositive) {

    // Instante do cruzamento em milissegundos.
    float now = millis();

    // Periodo entre cruzamentos, em segundos.
    float period = (now - lastZeroTime) / 1000.0;

    // Intervalo de aceitacao original do algoritmo.
    if (period > 0.2 && period < 2.0) {

      rpmZero = (1.0 / period) * 60.0;
    }

    // Atualiza a referencia temporal do cruzamento.
    lastZeroTime = now;
  }

  // Atualiza o estado anterior do sinal.
  lastSignPositive = signPositive;

  // ================= ARMAZENAMENTO CSV =================

  salvarCSV(
    msPC, tESP,
    X1, Y1, Z1,
    X2, Y2, Z2,
    X3, Y3, Z3
  );

  // Atualizacao do indice do buffer circular.
  index = (index + 1) % maxPoints;
}

// ================= ARQUIVO CSV =================

void salvarCSV(
  long msPC, long tESP,
  float X1, float Y1, float Z1,
  float X2, float Y2, float Z2,
  float X3, float Y3, float Z3
) {

  // Data e hora do registro.
  String dataHora =
    new SimpleDateFormat("dd/MM/yyyy HH:mm:ss")
    .format(new Date());

  // Conversao dos tempos relativos para milissegundos.
  float msPC_rel = (msPC - tempoInicialPC) / 1000.0;

  float tESP_rel = (tESP - tempoInicialESP) / 1000.0;

  /*
   * Armazenamento das nove componentes de aceleracao
   * sem a aplicacao do filtro digital do Processing.
   *
   * Os sinais filtrados sao utilizados na visualizacao
   * grafica e na estimativa de RPM por Zero Crossing.
   */

  output.println(

    dataHora + ";" +

    nf(msPC_rel, 0, 3) + ";" +
    nf(tESP_rel, 0, 3) + ";" +

    nf(X1, 0, 3) + ";" +
    nf(Y1, 0, 3) + ";" +
    nf(Z1, 0, 3) + ";" +

    nf(X2, 0, 3) + ";" +
    nf(Y2, 0, 3) + ";" +
    nf(Z2, 0, 3) + ";" +

    nf(X3, 0, 3) + ";" +
    nf(Y3, 0, 3) + ";" +
    nf(Z3, 0, 3) + ";" +

    nf(rpmZero, 0, 3)
  );

  // Envia os registros pendentes ao arquivo.
  output.flush();
}

// ================= VISUALIZACAO GRAFICA =================

void desenharGraficos() {

  strokeWeight(2);

  int pontosTela = width;

  // Determina a posicao inicial da janela de visualizacao.
  int start =
    (index - pontosTela - offsetView + maxPoints)
    % maxPoints;

  for (int i = 1; i < pontosTela; i++) {

    int idx1 = (start + i - 1) % maxPoints;
    int idx2 = (start + i) % maxPoints;

    // Coordenadas dos pontos anteriores.
    float y1 = height/2 - sensorData[0][idx1]*zoomY;
    float y2 = height/2 - sensorData[1][idx1]*zoomY;
    float y3 = height/2 - sensorData[2][idx1]*zoomY;

    // Coordenadas dos pontos seguintes.
    float y1b = height/2 - sensorData[0][idx2]*zoomY;
    float y2b = height/2 - sensorData[1][idx2]*zoomY;
    float y3b = height/2 - sensorData[2][idx2]*zoomY;

    // Sensor 1 - Verde.
    stroke(0, 255, 0);
    line(i-1, y1, i, y1b);

    // Sensor 2 - Azul.
    stroke(0, 0, 255);
    line(i-1, y2, i, y2b);

    // Sensor 3 - Vermelho.
    stroke(255, 0, 0);
    line(i-1, y3, i, y3b);
  }
}

// ================= INFORMACOES DA INTERFACE =================

void mostrarInformacoes() {

  fill(255);

  textSize(16);

  // Velocidade de rotacao estimada por Zero Crossing.
  text(
    "RPM ZERO: " + nf(rpmZero, 1, 2),
    width-300, 40
  );

  // Estado da aquisicao.
  text(
    "PAUSADO: " + pausado,
    width-300, 70
  );
}

// ================= LEGENDA =================

void desenharLegenda() {

  noStroke();

  // Sensor 1 - Verde.
  fill(0, 255, 0);
  rect(20, 20, 15, 15);

  fill(255);
  text("Sensor 1 (Y1)", 45, 33);

  // Sensor 2 - Azul.
  fill(0, 0, 255);
  rect(20, 45, 15, 15);

  fill(255);
  text("Sensor 2 (Y2)", 45, 58);

  // Sensor 3 - Vermelho.
  fill(255, 0, 0);
  rect(20, 70, 15, 15);

  fill(255);
  text("Sensor 3 (Y3)", 45, 83);
}

// ================= CONTROLE PELO TECLADO =================

void keyPressed() {

  // Barra de espaco: pausa ou retoma a aquisicao.
  if (key == ' ') {

    pausado = !pausado;
  }

  // Seta esquerda: navega para registros anteriores.
  if (keyCode == LEFT) {

    offsetView += 50;
  }

  // Seta direita: retorna aos registros recentes.
  if (keyCode == RIGHT) {

    offsetView -= 50;
  }

  // Limites de navegacao no buffer circular.
  offsetView = constrain(
    offsetView,
    0,
    max(0, maxPoints - width)
  );

  // Seta superior: aumenta o zoom vertical.
  if (keyCode == UP) {

    zoomY *= 1.2;
  }

  // Seta inferior: reduz o zoom vertical.
  if (keyCode == DOWN) {

    zoomY /= 1.2;
  }
}
