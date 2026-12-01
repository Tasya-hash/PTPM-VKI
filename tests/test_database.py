import unittest
from src.database import DatabaseRepository, MAX_NAME_LEN, MAX_MESSAGE_LEN


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self):
        # каждый тест — своя in-memory бд
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # add
    def test_add_success(self):
        self.assertTrue(self.repo.add(1, "alice", "Hello"))
        row = self.repo.get_by_id(1)
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "alice")
        self.assertEqual(row["message"], "Hello")

    def test_add_duplicate_id_raises(self):
        self.repo.add(1, "alice", "Hello")
        with self.assertRaises(ValueError):
            self.repo.add(1, "bob", "Duplicate")

    def test_add_too_long_message_raises(self):
        with self.assertRaises(ValueError):
            self.repo.add(2, "alice", "x" * (MAX_MESSAGE_LEN + 1))

    def test_add_wrong_type_raises(self):
        with self.assertRaises(TypeError):
            self.repo.add("1", "alice", "Hello")  # id строкой

    # get_by_id
    def test_get_by_id_existing(self):
        self.repo.add(10, "carol", "msg")
        row = self.repo.get_by_id(10)
        self.assertEqual(row["id"], 10)

    def test_get_by_id_missing_returns_none(self):
        self.assertIsNone(self.repo.get_by_id(999))

    # get_by_name
    def test_get_by_name_returns_all(self):
        self.repo.add(1, "alice", "one")
        self.repo.add(2, "bob", "two")
        self.repo.add(3, "alice", "three")
        rows = self.repo.get_by_name("alice")
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["id"] for r in rows}, {1, 3})

    def test_get_by_name_empty(self):
        self.assertEqual(self.repo.get_by_name("nobody"), [])

    # update
    def test_update_success(self):
        self.repo.add(5, "dave", "old")
        self.assertTrue(self.repo.update(5, "new message"))
        self.assertEqual(self.repo.get_by_id(5)["message"], "new message")

    def test_update_missing_raises(self):
        with self.assertRaises(ValueError):
            self.repo.update(404, "anything")

    def test_update_too_long_raises(self):
        self.repo.add(6, "eve", "old")
        with self.assertRaises(ValueError):
            self.repo.update(6, "x" * (MAX_MESSAGE_LEN + 1))

    # delete
    def test_delete_success(self):
        self.repo.add(7, "frank", "bye")
        self.assertTrue(self.repo.delete(7))
        self.assertIsNone(self.repo.get_by_id(7))

    def test_delete_missing_returns_false(self):
        self.assertFalse(self.repo.delete(12345))


if __name__ == "__main__":
    unittest.main()

#python -m unittest discover -s tests -v