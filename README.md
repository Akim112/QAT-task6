# Задание 6: статический анализ и CI

## Запуск локально

```bash
bash scripts/run_static_analysis.sh
```

Скрипт добавляет пользовательский каталог Python-команд в `PATH` и устанавливает закреплённые зависимости проекта и анализаторов перед проверками. При желании зависимости можно установить заранее: `python3 -m pip install -r requirements.txt -r requirements-dev.txt`.

Проверки выполняются в порядке, заданном в PDF. Их консольные логи и итоговый Markdown находятся в `reports/`. Подробный разбор изменений и обоснование настроек приведены в [ANALYSIS.md](ANALYSIS.md).

На `push` и `pull_request` те же команды запускаются в GitHub Actions. Отчёт публикуется в Summary запуска и как artifact `static-analysis-report`.
