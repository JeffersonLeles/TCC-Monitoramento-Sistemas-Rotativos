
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
 * Hardware:
 * - Microcontrolador ESP32-S3
 * - Tres acelerometros MEMS ADXL345
 *
 * Tecnologias:
 * - Arduino IDE
 * - Linguagem C/C++
 * - Comunicacao SPI
 * - Wi-Fi e UDP
 * - FreeRTOS
 *
 * Finalidade:
 * Aquisicao sequencial de nove componentes de aceleracao,
 * registro temporal e transmissao sem fio dos dados para
 * uma estacao computacional.
 *
 * Nota:
 * Versao destinada a disponibilizacao academica, baseada
 * no firmware utilizado nos ensaios experimentais do TCC.
 * Os parametros particulares da rede foram substituidos
 * por valores genericos e os comentarios foram ampliados.
 *
 * ============================================================
 */

#include <WiFi.h>
#include <WiFiUdp.h>
#include <SPI.h>

// ===================== WIFI =====================

// Configurar conforme a rede Wi-Fi utilizada.
const char* ssid = "NOME_DA_REDE";
const char* password = "SENHA_DA_REDE";

WiFiUDP udp;

// Endereco IP do computador receptor.
// Substituir pelo endereco correspondente a rede utilizada.
const char* udpAddress = "192.168.1.100";
const int udpPort = 3333;

// ===================== SPI PINS =====================

// Pinos compartilhados do barramento SPI.
#define PIN_SCK   13
#define PIN_MOSI  44
#define PIN_MISO  43

// Pinos individuais de selecao dos acelerometros.
#define CS1_PIN   1
#define CS2_PIN   12
#define CS3_PIN   11

// ===================== ADXL345 REG =====================

// Enderecos dos registradores do ADXL345.
#define DEVID        0x00
#define BW_RATE      0x2C
#define POWER_CTL    0x2D
#define DATA_FORMAT  0x31
#define DATAX0       0x32

// Frequencia de comunicacao SPI: 5 MHz.
#define SPI_CLK_HZ   5000000

// ===================== PACOTE BINARIO =====================

// Estrutura compacta enviada via UDP.
// Tamanho total: 22 bytes.
//
// Timestamp: 4 bytes.
// Nove componentes de aceleracao: 18 bytes.

struct __attribute__((packed)) Packet {
  uint32_t tESP;  // Timestamp em microssegundos.

  int16_t x1,y1,z1;
  int16_t x2,y2,z2;
  int16_t x3,y3,z3;
};

// Buffer de software para leitura dos seis bytes
// correspondentes aos tres eixos de cada acelerometro.
// Nao representa a FIFO interna do ADXL345.
uint8_t fifoBuf[6];

// ===================== FUNCOES SPI =====================

// Seleciona o dispositivo SPI.
inline void csLow(int cs) {
  digitalWrite(cs, LOW);
}

// Desseleciona o dispositivo SPI.
inline void csHigh(int cs) {
  digitalWrite(cs, HIGH);
}

// Escrita de um valor em um registrador do ADXL345.
void adxlWrite(int cs, uint8_t reg, uint8_t val) {

  SPI.beginTransaction(
    SPISettings(SPI_CLK_HZ, MSBFIRST, SPI_MODE3)
  );

  csLow(cs);

  SPI.transfer(reg);
  SPI.transfer(val);

  csHigh(cs);

  SPI.endTransaction();
}

// Leitura sequencial de multiplos registradores.
void adxlReadMulti(int cs, uint8_t startReg,
                   uint8_t* buf, int len) {

  SPI.beginTransaction(
    SPISettings(SPI_CLK_HZ, MSBFIRST, SPI_MODE3)
  );

  csLow(cs);

  // Habilita leitura e acesso a multiplos bytes.
  SPI.transfer(0xC0 | startReg);

  for (int i = 0; i < len; i++) {
    buf[i] = SPI.transfer(0x00);
  }

  csHigh(cs);

  SPI.endTransaction();
}

// Configuracao individual dos acelerometros ADXL345.
void adxlInit(int cs) {

  // Modo FULL_RES e faixa nominal de +/-16 g.
  adxlWrite(cs, DATA_FORMAT, 0x0B);

  // Taxa interna de saida de dados (ODR): 3200 Hz.
  adxlWrite(cs, BW_RATE, 0x0F);

  // Habilita o modo de medicao.
  adxlWrite(cs, POWER_CTL, 0x08);
}

// ===================== TASK DE AQUISICAO =====================

void taskAquisicao(void* parameter) {

  // Conversao dos valores digitais para m/s².
  // Sensibilidade nominal adotada: 0,0039 g/LSB.
  // Aceleracao gravitacional adotada: 9,81 m/s².
  const float scale = 0.0039f * 9.81f;

  Packet pkt;

  while (true) {

    // Referencia temporal registrada no inicio
    // de cada ciclo de aquisicao.
    pkt.tESP = micros();

    // Identificacao dos tres acelerometros.
    int csPins[3] = {CS1_PIN, CS2_PIN, CS3_PIN};

    // Leitura sequencial dos tres sensores.
    // As leituras nao sao fisicamente simultaneas.
    for (int s = 0; s < 3; s++) {

      adxlReadMulti(csPins[s], DATAX0, fifoBuf, 6);

      // Reconstrucao dos valores digitais de 16 bits.
      int16_t xRaw = (fifoBuf[1] << 8) | fifoBuf[0];
      int16_t yRaw = (fifoBuf[3] << 8) | fifoBuf[2];
      int16_t zRaw = (fifoBuf[5] << 8) | fifoBuf[4];

      /*
       * Conversao para m/s² e multiplicacao por 1000
       * para transmissao em formato inteiro.
       *
       * LIMITACAO NUMERICA:
       *
       * A representacao em int16_t restringe a faixa
       * numerica transmitida a aproximadamente +/-3,34 g,
       * apesar da configuracao nominal de +/-16 g.
       *
       * Valores fora da faixa representavel podem
       * comprometer os dados transmitidos.
       *
       * A implementacao original foi preservada para
       * manter a correspondencia com a metodologia
       * empregada nos ensaios experimentais do TCC.
       */

      int16_t x = (int16_t)((xRaw * scale) * 1000);
      int16_t y = (int16_t)((yRaw * scale) * 1000);
      int16_t z = (int16_t)((zRaw * scale) * 1000);

      // Organizacao dos dados do acelerometro 1.
      if (s == 0) {
        pkt.x1 = x;
        pkt.y1 = y;
        pkt.z1 = z;
      }

      // Organizacao dos dados do acelerometro 2.
      if (s == 1) {
        pkt.x2 = x;
        pkt.y2 = y;
        pkt.z2 = z;
      }

      // Organizacao dos dados do acelerometro 3.
      if (s == 2) {
        pkt.x3 = x;
        pkt.y3 = y;
        pkt.z3 = z;
      }
    }

    // Transmissao do pacote binario via UDP.
    udp.beginPacket(udpAddress, udpPort);

    udp.write((uint8_t*)&pkt, sizeof(pkt));

    udp.endPacket();

    // Suspensao da tarefa por tres ticks do FreeRTOS.
    // A duracao em segundos depende da taxa de ticks.
    vTaskDelay(3);
  }
}

// ===================== SETUP =====================

void setup() {

  // Sequencia original de inicializacao preservada.
  Serial.println(WiFi.localIP());
  Serial.begin(115200);

  // Configuracao dos pinos Chip Select.
  pinMode(CS1_PIN, OUTPUT);
  pinMode(CS2_PIN, OUTPUT);
  pinMode(CS3_PIN, OUTPUT);

  // Mantem os sensores inicialmente desselecionados.
  csHigh(CS1_PIN);
  csHigh(CS2_PIN);
  csHigh(CS3_PIN);

  // Inicializacao do barramento SPI.
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI);

  // Conexao com a rede Wi-Fi.
  WiFi.begin(ssid, password);

  // Aguarda o estabelecimento da conexao.
  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
  }

  // Inicializacao dos tres acelerometros.
  adxlInit(CS1_PIN);
  adxlInit(CS2_PIN);
  adxlInit(CS3_PIN);

  // Criacao da tarefa de aquisicao no Core 1.
  xTaskCreatePinnedToCore(
    taskAquisicao,  // Funcao executada pela tarefa.
    "Aquisicao",    // Nome da tarefa.
    4096,           // Tamanho da pilha em bytes.
    NULL,           // Parametros da tarefa.
    3,              // Prioridade.
    NULL,           // Identificador da tarefa.
    1               // Nucleo de execucao.
  );
}

// ===================== LOOP =====================

// O processamento principal ocorre na tarefa FreeRTOS.
void loop() {}
