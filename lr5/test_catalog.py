import unittest
from pathlib import Path
from .catalog import CatalogError, CatalogService, JsonRepository, RequirementFilter


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.service = CatalogService(
            JsonRepository(Path(__file__).with_name("catalog.json")))

    def ids(self, **filters):
        result = self.service.search(filters)
        self.assertEqual(result["count"], len(result["items"]))
        return [v["id"] for v in result["items"]]

    def test_published(self):
        self.assertEqual(self.ids(), [1, 2, 3, 4])

    def test_title_casefold(self):
        self.assertEqual(self.ids(q="PYTHON"), [1])

    def test_company(self):
        self.assertEqual(self.ids(q="техстарт"), [1])

    def test_description(self):
        self.assertEqual(self.ids(q="анализ данных"), [2])

    def test_and(self):
        self.assertEqual(self.ids(direction="Разработка ПО",
                                  employment="Стажировка",
                                  format="Удалённо",
                                  experience="Без опыта"), [1, 3])

    def test_exp_zero_and_explicit(self):
        self.assertEqual(self.ids(experience="Без опыта"), [1, 3])

    def test_unknown_any(self):
        self.assertIn(2, self.ids(experience="Любой уровень"))

    def test_unknown_no_experience(self):
        self.assertNotIn(2, self.ids(experience="Без опыта"))
        v = self.service.repository.all()[1]
        for unknown in (None, "", "неизвестно", False):
            self.assertFalse(RequirementFilter.matches(
                dict(v, experience_years=unknown), {"experience": "Без опыта"}))

    def test_empty(self):
        self.assertEqual(self.ids(q="несуществующая должность"), [])

    def test_invalid_filter(self):
        for filters in ({"experience": "Любой стаж"}, {"format": "Луна"},
                        {"unexpected": "x"}, {"q": 10}):
            with self.assertRaises(CatalogError) as ctx:
                self.service.search(filters)
            self.assertEqual(ctx.exception.code, "INVALID_FILTER")

    def test_get_visible(self):
        self.assertEqual(self.service.get_vacancy(1)["id"], 1)

    def test_get_hidden(self):
        for value in (5, 999):
            with self.assertRaises(CatalogError) as ctx:
                self.service.get_vacancy(value)
            self.assertEqual(ctx.exception.code, "NOT_FOUND")

    def test_get_invalid_id(self):
        with self.assertRaises(CatalogError) as ctx:
            self.service.get_vacancy(0)
        self.assertEqual(ctx.exception.code, "INVALID_ID")


if __name__ == "__main__":
    unittest.main()
