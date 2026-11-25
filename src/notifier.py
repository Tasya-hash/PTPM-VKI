import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

#для единого стандарта отправки уведомлений и переключения между ними
class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> bool:
        ...


class EmailNotifier(Notifier):

    def __init__(self):
        self.sent_messages = []

    def send(self, message: str) -> bool:
        logger.info(f"[EMAIL] Отправлено: {message}")
        self.sent_messages.append(message)
        return True
