# СтартКарьера — ЛР № 5, вариант 25
[Запустить прототип](https://levladimirlom-glitch.github.io/StartKaryera-LR2/lr5/prototype.html) — один HTML-файл, без установки.
Версия v0.3.0. [Задача #5](https://github.com/levladimirlom-glitch/StartKaryera-LR2/issues/5).
## Проверка
Из корня репозитория:
```sh
python -m lr5.cli search --q "Python ТехСтарт"
python -m lr5.run_tests
python -m unittest lr5.test_catalog -v
node lr5/test_web_logic.js
```
Ожидается ID 1, 28 PASS, 13 unittest OK, 14 JS PASS соответственно.
## Материалы
- [Требования](requirements.md), [версия](VERSION), [Changelog](CHANGELOG.md), [Release notes](RELEASE_NOTES.md).
- [Технический долг](technical-debt.md), [CI/CD и безопасность](ci-security-retro.md).
- Исходники: catalog.py, cli.py, catalog.json, prototype.html.
- Результаты: baseline-results.json / baseline-web-results.json; refactor-results.json / refactor-web-results.json; results.json / web-results.json; regression.txt; before-change.json / after-change.json.
