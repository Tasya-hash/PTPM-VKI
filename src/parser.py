from typing import List, Dict
import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
}


class ForumParser:
    # извлекает комментарии со страницы форума.


    def __init__(self, headers: dict | None = None, timeout: int = 10):
        self.headers = headers or DEFAULT_HEADERS
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    # загрузка страницы
    def fetch_html(self, url: str) -> str:
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        # явно задаём кодировку, чтобы не было кракозябр
        if response.encoding is None or response.encoding.lower() == "iso-8859-1":
            response.encoding = response.apparent_encoding
        return response.text

    # парсинг
    def parse_html(self, html: str) -> List[Dict]:
        soup = BeautifulSoup(html, "lxml")
        result: List[Dict] = []

        for post in soup.select("div.post"):
            raw_id = post.get("id", "")
            # id="post-12345" -> 12345
            digits = "".join(ch for ch in raw_id if ch.isdigit())
            if not digits:
                continue

            username_tag = post.select_one(".username")
            message_tag = post.select_one(".message")
            if username_tag is None or message_tag is None:
                continue

            result.append(
                {
                    "id": int(digits),
                    "name": username_tag.get_text(strip=True),
                    # сохраняем внутреннюю html-разметку поста
                    "message": message_tag.decode_contents().strip(),
                }
            )
        return result

    def parse_page(self, url: str) -> List[Dict]:
        html = self.fetch_html(url)
        return self.parse_html(html)

    # сохранение в БД
    def save_to_db(self, parsed_data: List[Dict], repository) -> int:
        saved = 0
        for item in parsed_data:
            try:
                if repository.add(item["id"], item["name"], item["message"]):
                    saved += 1
            except ValueError:
                # дубликаты пропускаем
                continue
        return saved