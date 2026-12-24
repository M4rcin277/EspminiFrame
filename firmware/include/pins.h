#pragma once
// Piny ramki. -1 = jeszcze nie sprawdzony

constexpr int PIN_SCK     = -1;  // zegar SPI, wspólny dla ekranu i karty
constexpr int PIN_MOSI    = -1;  // dane do ekranu i karty
constexpr int PIN_MISO    = -1;  // dane z karty SD (bez MISO ekranu)
constexpr int PIN_TFT_CS  = -1;  // wybór ekranu
constexpr int PIN_SD_CS   = -1;  // wybór karty
constexpr int PIN_TFT_DC  = -1;  // rozkaz albo obraz
constexpr int PIN_TFT_RST = -1;  // reset ekranu
constexpr int PIN_TFT_LED = -1;  // jasność
constexpr int PIN_BATTERY = -1;  // pomiar baterii, tylko GPIO0-4

// bez pinów program się nie skompiluje
static_assert(PIN_SCK >= 0 && PIN_MOSI >= 0 && PIN_MISO >= 0 && PIN_TFT_CS >= 0 &&
                  PIN_SD_CS >= 0 && PIN_TFT_DC >= 0,
              "Uzupelnij piny w include/pins.h");
