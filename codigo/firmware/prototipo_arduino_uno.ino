// Irrigacao automatica + luz de cultivo para tomate
// Arduino Uno/Nano | sensor capacitivo de umidade v1.2 | rele 2 canais | boia de nivel

const int PIN_UMIDADE = A0;   // sensor capacitivo
const int PIN_BOIA    = 2;    // boia do reservatorio (LOW = sem agua)
const int PIN_BOMBA   = 7;    // rele 1 -> bomba
const int PIN_LUZ     = 8;    // rele 2 -> fita LED grow

// Calibre: leia o valor com o sensor no ar (SECO) e mergulhado na agua (MOLHADO)
const int SECO    = 520;
const int MOLHADO = 260;
const int LIMIAR_REGAR = 45;  // % abaixo do qual rega
const unsigned long TEMPO_BOMBA = 4000UL;          // 4 s por rega
const unsigned long ESPERA_ABSORCAO = 15UL * 60000; // 15 min entre regas

// Fotoperiodo: 16 h luz / 8 h escuro, contado a partir de ligar o Arduino
// (ligue o sistema no horario em que a luz deve acender, ex. 6h)
const unsigned long CICLO = 24UL * 3600000;
const unsigned long LUZ_ON = 16UL * 3600000;

// Muitos modulos de rele ligam com LOW
const int RELE_ON = LOW, RELE_OFF = HIGH;

unsigned long ultimaRega = 0;

int umidadePct() {
  long soma = 0;
  for (int i = 0; i < 10; i++) { soma += analogRead(PIN_UMIDADE); delay(10); }
  int bruto = soma / 10;
  return constrain(map(bruto, SECO, MOLHADO, 0, 100), 0, 100);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_BOIA, INPUT_PULLUP);
  pinMode(PIN_BOMBA, OUTPUT); digitalWrite(PIN_BOMBA, RELE_OFF);
  pinMode(PIN_LUZ, OUTPUT);   digitalWrite(PIN_LUZ, RELE_OFF);
}

void loop() {
  unsigned long agora = millis();

  // Luz
  digitalWrite(PIN_LUZ, (agora % CICLO) < LUZ_ON ? RELE_ON : RELE_OFF);

  // Irrigacao por umidade, nao por relogio
  int u = umidadePct();
  bool temAgua = digitalRead(PIN_BOIA) == HIGH;
  Serial.print("Umidade: "); Serial.print(u); Serial.print("%  Agua: "); Serial.println(temAgua ? "ok" : "VAZIO");

  if (u < LIMIAR_REGAR && temAgua && (ultimaRega == 0 || agora - ultimaRega > ESPERA_ABSORCAO)) {
    digitalWrite(PIN_BOMBA, RELE_ON);
    delay(TEMPO_BOMBA);
    digitalWrite(PIN_BOMBA, RELE_OFF);
    ultimaRega = agora;
  }

  delay(5000);
}
