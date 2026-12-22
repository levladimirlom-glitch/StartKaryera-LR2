"""Прикладная логика каталога «СтартКарьера»."""
import json
from pathlib import Path

LOOKUPS = {
    "company": ("companies", "company_id"),
    "direction": ("directions", "direction_id"),
    "employment": ("employment_types", "employment_type_id"),
    "format": ("work_formats", "work_format_id"),
}


class CatalogError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class JsonRepository:
    """Читает данные и соединяет записи по внешним ключам."""
    def __init__(self, path):
        self._data = json.loads(Path(path).read_text(encoding="utf-8"))

    def names(self, key):
        table, _ = LOOKUPS[key]
        return {x["name"] for x in self._data[table]}

    def all(self):
        maps = {key: {x["id"]: x["name"] for x in self._data[table]}
                for key, (table, _) in LOOKUPS.items()}
        rows = [dict(v, **{key: maps[key][v[fk]]
                           for key, (_, fk) in LOOKUPS.items()})
                for v in self._data["vacancies"]]
        for v in rows:
            for field in ("title", "company", "description"):
                if not isinstance(v.get(field), str):
                    raise CatalogError("DATA_ERROR",
                                       f"Вакансия {v.get('id')}: поле {field} должно быть строкой")
        return rows


class FilterValidator:
    """Проверяет допустимость параметров до поиска."""
    def __init__(self, repository):
        self.repository = repository

    def validate(self, filters):
        allowed = {"q", "direction", "employment", "format", "experience"}
        if not isinstance(filters, dict) or set(filters) - allowed:
            raise CatalogError("INVALID_FILTER", "Неизвестный параметр")
        for key, value in filters.items():
            if not isinstance(value, str):
                raise CatalogError("INVALID_FILTER", f"Строка для {key}")
        exp = filters.get("experience", "Любой уровень")
        if exp not in ("Любой уровень", "Без опыта"):
            raise CatalogError("INVALID_FILTER", "Недопустимый опыт")
        for key in ("direction", "employment", "format"):
            names = self.repository.names(key)
            value = filters.get(key, "Любое")
            if value != "Любое" and value not in names:
                raise CatalogError("INVALID_FILTER", f"Недопустимый {key}")


class RequirementFilter:
    """Чистая функция проверки вакансии по всем активным условиям."""
    @staticmethod
    def matches_text(v, query):
        words = query.casefold().split()
        return all(any(word in v[x].casefold()
                       for x in ("title", "company", "description"))
                   for word in words)

    @staticmethod
    def matches_attributes(v, f):
        return all(f.get(key, "Любое") in ("Любое", v[key])
                   for key in ("direction", "employment", "format"))

    @staticmethod
    def matches_experience(v, f):
        if f.get("experience") != "Без опыта":
            return True
        years = v["experience_years"]
        return type(years) is int and years == 0

    @classmethod
    def matches(cls, v, f):
        return (v["status"] == "Опубликована"
                and cls.matches_text(v, f.get("q", ""))
                and cls.matches_attributes(v, f)
                and cls.matches_experience(v, f))


class CatalogService:
    def __init__(self, repository):
        self.repository = repository
        self.validator = FilterValidator(repository)

    def list_published(self):
        return self.search({})

    def search(self, filters):
        self.validator.validate(filters)
        rows = [v for v in self.repository.all()
                if RequirementFilter.matches(v, filters)]
        return {"count": len(rows), "items": rows}

    def get_vacancy(self, vacancy_id):
        if type(vacancy_id) is not int or vacancy_id <= 0:
            raise CatalogError("INVALID_ID", "ID должен быть целым > 0")
        for v in self.repository.all():
            if v["id"] == vacancy_id and v["status"] == "Опубликована":
                return v
        raise CatalogError("NOT_FOUND", "Вакансия не найдена")
