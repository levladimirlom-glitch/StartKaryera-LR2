# СтартКарьера — лабораторная работа № 3 (вариант 25)

Минимальный запускаемый прототип поиска опубликованных студенческих вакансий.
## Быстрый запуск в браузере

1. Откройте [веб-прототип «СтартКарьера»](https://levladimirlom-glitch.github.io/StartKaryera-LR2/lr3/prototype.html) в браузере.
2. Выберите условия поиска и нажмите «Найти вакансии». Для запуска не требуется скачивание или установка Python.
3. Для автономного запуска можно скачать [prototype.html](prototype.html) и открыть его локально.

GitHub Pages: ветка main, каталог / (root). Файл lr3/prototype.html содержит HTML, CSS, JavaScript и встроенные демонстрационные данные. Фильтрация и просмотр карточек выполняются в браузере без серверного API.

## Запуск Python-реализации и тестов

Python 3.10+; сторонние зависимости не требуются. Запускать из корня репозитория.

```bash
python -m lr3.cli list
python -m lr3.cli search --direction "Разработка ПО" --employment "Стажировка" --format "Удалённо" --experience "Без опыта"
python -m lr3.cli search --q "несуществующая должность"
python -m lr3.cli search --experience "Любой стаж"
python -m lr3.cli get 1
python -m unittest lr3.test_catalog -v
```

Корректный комбинированный поиск возвращает count=2, ID 1 и 3. Пустая выдача — успешный результат count=0. Недопустимый параметр даёт INVALID_FILTER, код завершения 2. Отсутствующая или снятая с публикации вакансия даёт NOT_FOUND. Некорректные типы полей title, company, description отклоняются с DATA_ERROR и кодом завершения 3; веб-интерфейс отображает сообщение об ошибке данных. Все 13 автоматических проверок пройдены локально.

## Архитектура
- [Компоненты UML (Graphviz DOT)](architecture.dot)
- [ER-модель (Graphviz DOT)](er.dot)
- [Прикладная логика](catalog.py): CatalogService, RequirementFilter, FilterValidator, JsonRepository.
- [CLI](cli.py): локальный программный интерфейс; HTTP-сервер не реализован.
- [Нормализованный набор данных](catalog.json): пять сущностей. Исходные данные ЛР2 преобразованы, «Без опыта» и 0 представлены как целое 0, неизвестный опыт — null.
- [Тесты](test_catalog.py), [фактический результат локального запуска](test-results.txt).

Контракт CatalogService:
- list_published() → {count, items}.
- search(filters) → {count, items}; параметры q, direction, employment, format, experience; неверные значения → INVALID_FILTER.
- get_vacancy(id) → объект вакансии; INVALID_ID / NOT_FOUND.
- Все активные условия объединяются по И; текст сравнивается без учёта регистра. При активном «Без опыта» допускается только числовой 0; null исключается. При «Любой уровень» опыт игнорируется.

Диаграммы можно отрисовать командами `dot -Tpng lr3/architecture.dot -o architecture.png` и `dot -Tpng lr3/er.dot -o er.png`. Graphviz нужен только для диаграмм, не для выполнения прототипа.
