import os
import unittest
from src.parser import ForumParser
from src.database import DatabaseRepository

FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "sample_page.html")


class TestForumParser(unittest.TestCase):

    def setUp(self):
        with open(FIXTURE_PATH, encoding="utf-8") as f:
            self.html = f.read()
        self.parser = ForumParser()

    # parse_html
    def test_parse_html_extracts_all_posts(self):
        data = self.parser.parse_html(self.html)
        self.assertEqual(len(data), 3)
        self.assertEqual([d["id"] for d in data], [101, 102, 103])

    def test_parse_html_extracts_fields(self):
        data = self.parser.parse_html(self.html)
        first = data[0]
        self.assertEqual(first["name"], "alice")
        self.assertIn("<b>мир</b>", first["message"])
        #  html-сущности декодированы, теги сохранены
        self.assertIn("&", data[1]["message"])
        self.assertIn("<i>курсива</i>", data[1]["message"])

    # save_to_db
    def test_save_to_db_persists_all(self):
        repo = DatabaseRepository(":memory:")
        try:
            data = self.parser.parse_html(self.html)
            saved = self.parser.save_to_db(data, repo)
            self.assertEqual(saved, 3)
            self.assertEqual(len(repo.get_by_name("alice")), 2)
        finally:
            repo.close()

    def test_save_to_db_skips_duplicates(self):
        repo = DatabaseRepository(":memory:")
        try:
            data = self.parser.parse_html(self.html)
            self.parser.save_to_db(data, repo)
            # повторное сохранение не падает, ничего нового не добавляет
            saved_again = self.parser.save_to_db(data, repo)
            self.assertEqual(saved_again, 0)
        finally:
            repo.close()


if __name__ == "__main__":
    unittest.main()

#python -m unittest discover -s tests -v