import logging
import os
import sys

from src.calculator import TriangleCalculator
from src.repository import TriangleRepository
from src.ui import ConsoleUserInterface
from src.notifier import EmailNotifier
from src.controller import Controller


LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_format = "%(asctime)s | [%(levelname)-7s] | %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"

logging.basicConfig(
    level=logging.DEBUG,
    format=log_format,
    datefmt=date_format,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(
            os.path.join(LOG_DIR, "file_txt.log"), encoding="utf-8"
        ),
    ],
)


def Main():
    logging.info("Приложение запущено")

    controller = Controller(
        ui=ConsoleUserInterface(),
        repository=TriangleRepository("triangles.db"),
        calculator=TriangleCalculator(),
        notifier=EmailNotifier(),
    )

    try:
        kind, error, from_cache = controller.process()
        print(f"\nРезультат: {kind}")
        if error:
            print(f"Ошибка: {error}")
        print(f"Источник: {'БД (кэш)' if from_cache else 'вычисление'}")
    except Exception:
        logging.critical("Критическая ошибка обработки запроса", exc_info=True)
        print("Критическая ошибка, см. лог.")
    finally:
        logging.info("Завершение работы приложения")


if __name__ == "__main__":
    Main()