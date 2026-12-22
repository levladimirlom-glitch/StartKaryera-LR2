# Лабораторная работа 4 — вариант 25
«СтартКарьера»: поведенческая и архитектурная модели, проверки качества.
Прототип LR3 не изменён. Все данные учебные. 

## Запуск (из корня репозитория)
Python 3.10+; внешние пакеты для тестов не нужны.
```bash
python -m lr4.run_tests
python -m unittest lr3.test_catalog -v
dot -Tpng -Gdpi=180 lr4/activity.dot -o activity.png
dot -Tpng -Gdpi=180 lr4/architecture.dot -o architecture.png
```
Graphviz используется только для воспроизведения схем.

В новом наборе 20 тестов: 19 PASS, 1 FAIL. Код завершения 1 ожидаем при наличии зафиксированного дефекта, не означает сбой самого тестового драйвера. Регрессия ЛР3: 13/13 PASS.

DEF-01 (открыт): при title=null в копии учебного JSON и активном q код вызывает casefold() у None. Вместо DATA_ERROR и exit 3 наблюдаются AttributeError и exit 1. Драйвер создаёт временную копию; оригинальный каталог не меняется. Рекомендация: валидировать типы текстовых полей при загрузке, возвращать структурированный DATA_ERROR, повторить TC-20 и регрессию. Исправление не заявлено.

Файлы: activity.dot, architecture.dot, run_tests.py, results.json, summary.txt, regression.txt, ai-review.md.
