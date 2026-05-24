"""
ЛР #3ex — TCP Speed Test
СЕРВЕР: приймає підключення і надсилає дані клієнту
Запуск: python server.py
"""

import socket
import time
import argparse

# ── Налаштування ────────────────────────────────────────────
HOST = "0.0.0.0"       # слухати на всіх інтерфейсах
PORT = 5201             # порт (як у iPerf)
BUFFER_SIZE = 256 * 1024  # 256 КБ — буфер одного надсилання
DURATION = 10           # секунд передачі (можна змінити)
# ────────────────────────────────────────────────────────────


def format_speed(bytes_per_sec: float) -> str:
    """Форматує швидкість у читабельний вигляд (біт/с та байт/с)."""
    bps = bytes_per_sec * 8  # біт/с
    for unit in ["біт/с", "Кбіт/с", "Мбіт/с", "Гбіт/с"]:
        if bps < 1024:
            break
        bps /= 1024
    # також у байт/с
    Bps = bytes_per_sec
    for Bunit in ["Б/с", "КБ/с", "МБ/с", "ГБ/с"]:
        if Bps < 1024:
            break
        Bps /= 1024
    return f"{bps:.2f} {unit}  ({Bps:.2f} {Bunit})"


def run_server():
    # Буфер заповнюємо нулями — реальні дані, не порожні пакети
    payload = b"\x00" * BUFFER_SIZE

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen(1)

        print(f"[Сервер] Слухаю на {HOST}:{PORT} ...")
        print(f"[Сервер] Буфер: {BUFFER_SIZE // 1024} КБ | Тривалість: {DURATION} с")
        print("-" * 55)

        while True:
            conn, addr = srv.accept()
            print(f"[Сервер] Підключено: {addr}")

            with conn:
                # ── Крок 1: отримати команду START ──────────────
                cmd = conn.recv(16).decode().strip()
                if cmd != "START":
                    print(f"[Сервер] Невідома команда: {cmd!r}")
                    continue

                # ── Крок 2: надсилати дані протягом DURATION с ──
                total_bytes = 0
                deadline = time.perf_counter() + DURATION
                t_start = time.perf_counter()

                print(f"[Сервер] Надсилаю дані {DURATION} с...")

                while time.perf_counter() < deadline:
                    sent = conn.send(payload)
                    total_bytes += sent

                elapsed = time.perf_counter() - t_start

                # ── Крок 3: надіслати сигнал DONE ───────────────
                conn.sendall(b"DONE")

                # ── Результат ────────────────────────────────────
                speed = total_bytes / elapsed
                print(f"[Сервер] Передано  : {total_bytes / 1_048_576:.2f} МБ")
                print(f"[Сервер] Час       : {elapsed:.3f} с")
                print(f"[Сервер] Швидкість : {format_speed(speed)}")
                print("-" * 55)
                print("[Сервер] Очікую наступного підключення...\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TCP Speed Test — Сервер")
    parser.add_argument("--port", type=int, default=PORT, help="Порт (default: 5201)")
    parser.add_argument("--duration", type=int, default=DURATION, help="Тривалість тесту в секундах")
    parser.add_argument("--buffer", type=int, default=BUFFER_SIZE, help="Розмір буфера в байтах")
    args = parser.parse_args()

    PORT = args.port
    DURATION = args.duration
    BUFFER_SIZE = args.buffer

    run_server()