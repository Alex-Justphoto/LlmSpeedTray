# LlmSpeedTray

[English](Home) · [Italiano](Home-it)

**Скорость генерации токенов LM Studio — прямо в системном трее Windows.**

[![Версия](https://img.shields.io/badge/версия-1.0-blue)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Языки](https://img.shields.io/badge/EN%20%C2%B7%20RU%20%C2%B7%20IT-lightgrey)](Languages-ru)

Программа показывает текущую скорость генерации токенов цифрой прямо на значке
в системном трее. Не нужно держать открытым окно LM Studio, переключаться между
вкладками или читать лог — скорость видна всегда, поверх любых окон.

![Иконки состояний](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/download/v1.0/tray-states-ru.png)

## Быстрый старт

1. Скачайте **[LlmSpeedTray-Setup.exe](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest/download/LlmSpeedTray-Setup.exe)**
2. Запустите — рядом появится папка `LlmSpeedTray` с программой
3. Запустите `LlmSpeedTray.exe` из неё
4. Если LM Studio генерирует — на значке сразу будет цифра скорости

Устанавливать ничего не нужно, Python не требуется.

## Документация

| Страница | О чём |
|---|---|
| **[Установка](Installation-ru)** | как поставить, автозапуск, первый запуск |
| **[Значок в трее](Tray-Icon-ru)** | что означает каждая иконка и цифра |
| **[Настройки](Settings-ru)** | адрес сервера, папка логов, галка API |
| **[Языки](Languages-ru)** | как переключить язык интерфейса |
| **[Решение проблем](Troubleshooting-ru)** | цифры нет, застыла, модель не та |

## Что показывает

- **скорость «здесь и сейчас»** — цифрой на значке
- **среднюю скорость за ответ** — в подсказке при наведении
- **имя загруженной модели**
- **что происходит:** генерация, обработка промпта или простой

## Чем не мешает

- читает лог LM Studio, а не дёргает сервер
- не отправляет промпты и не запускает генерацию
- не занимает видеопамять
- работает параллельно с любыми другими программами

## Требования

- Windows 10 или 11
- LM Studio с включённым локальным сервером (по умолчанию `http://127.0.0.1:1234`)

---

**Автор:** Alexey Kleymenov, Kazan, RU · [alexsheady@gmail.com](mailto:alexsheady@gmail.com)
