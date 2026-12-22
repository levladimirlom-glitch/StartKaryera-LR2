# Лабораторная работа 4 — вариант 25
«СтартКарьера»: поведенческая и архитектурная модели, проверки качества.
Самостоятельный веб-прототип ЛР4 опубликован на [GitHub Pages](https://levladimirlom-glitch.github.io/StartKaryera-LR2/lr4/prototype.html). Все данные учебные.

## Проверка веб-версии
Откройте веб-прототип по ссылке выше; установка не требуется. [Восемь браузерных сценариев и результаты](web-checks.md): 8 PASS.

## Запуск автоматических проверок (из корня репозитория)
Python 3.10+; внешние пакеты для тестов не нужны.
```bash
python -m lr4.run_tests
python -m unittest lr4.test_catalog -v
node lr4/test_web_logic.js
dot -Tpng -Gdpi=180 lr4/activity.dot -o activity.png
dot -Tpng -Gdpi=180 lr4/architecture.dot -o architecture.png
```
Graphviz используется только для воспроизведения схем.

В Python-наборе после исправления: 20 PASS, 0 FAIL. Регрессия исходных требований ЛР3 на коде ЛР4: 13/13 PASS.

DEF-01 (закрыт): при title=null ранее возникал AttributeError и exit 1. JsonRepository.all() теперь проверяет типы title, company, description; CLI возвращает DATA_ERROR и exit 3. TC-20 повторно пройден.

Файлы: activity.dot, architecture.dot, run_tests.py, results.json, summary.txt, regression.txt, ai-review.md.

## Веб-архитектура и дополнительные проверки
Исходники диаграмм: [активность](web-activity.dot), [архитектура](web-architecture.dot). Рендер: `dot -Tpng lr4/web-activity.dot -o web-activity.png`; аналогично для архитектуры.

JavaScript: [исходник тестов](test_web_logic.js), [фактические результаты](web-logic-results.json). 6 PASS, 0 FAIL: DEF-02 (закрыт) — validateRows() проверяет типы строк перед фильтрацией; render() отображает контролируемое сообщение DATA_ERROR. JS-06 повторно пройден на изолированной копии.

Итог ЛР4: 34 проверки, 34 PASS, 0 FAIL (26 автоматических проверок после исправления и 8 ранее выполненных браузерных сценариев исходной версии ЛР3); регрессия исходных требований ЛР3 на коде ЛР4: 13/13 PASS.


ЛР4 содержит собственные `catalog.py`, `cli.py`, `catalog.json`, `prototype.html`, `test_catalog.py`. Все тесты запускают только код ЛР4, без импортов из ЛР3. Исходная версия ЛР3 сохранена по прежнему URL.
