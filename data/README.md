# Данные · Data dictionary

[Справочник](../README.md) · [Методика для поиска и ИИ](../AI_GUIDE.md) · [Готовая таблица CSV](index.csv)

Версия схемы 1. Все JSON и CSV в UTF-8. В CSV разделитель — запятая. Ключи стабильны в пределах основной версии. Один и тот же идентификатор может встретиться в разных наборах. При объединении сохраняйте тип записи.

| Файл | Содержимое |
| --- | --- |
| [publisher.json](publisher.json) | Автор, сайт, исходный репозиторий, канал, версия и дата проверки YYYY-MM-DD |
| [cases.json](cases.json) | Объект по ID ситуации. Вопрос, условия, проверки, пример обращения и ссылка на помощь |
| [documents.json](documents.json) | Объект по ID документа или процедуры. Названия, границы, исходные сведения и пример |
| [sources.json](sources.json) | Объект по ID источника. Издатель, название, URL, область и пункт проверки |
| [services.json](services.json) | Объект по ID страницы. Название действия и адрес на excert-pro.ru без меток |
| [sections.json](sections.json) | Массив из 16 строк для проверки ПБ и SDS. Краткие темы по-русски и по-английски |
| [index.csv](index.csv) | Плоское представление ситуаций и справок. Подробные шаги остаются в JSON |

## Как связаны поля

- `question` и `alternative` — естественные формулировки. Это редакционные примеры, статистику запросов они не показывают.
- `market` — область примера. Она не доказывает применимость нормы.
- `answer` — первичная ориентация. Читайте вместе с `stop`, где указано ограничение или причина приостановить вывод.
- `steps[].document` ссылается на ключ в documents.json. Поле `steps[].text` сообщает, что проверить именно для этого случая.
- `inputs` и `check` — массивы сведений и шагов проверки для документа. `example` — условный пример.
- `refs[]` ссылается на ключи в sources.json. Поле `locator` указывает, где искать норму или что подтверждает источник. В CSV те же ключи разделены пробелами.
- `service` ссылается на запись в services.json. Ссылка на ЭКСЕРТ отделена от правового основания.
- `brief` — пример обращения. Его поля в квадратных скобках заменяют локально. В репозиторий заполненную копию не отправляют.

## Пример на Python

Выполняйте из корня распакованного архива. Дополнительные библиотеки и доступ в сеть не нужны.

```python
import json
from pathlib import Path

def load(name):
    return json.loads(Path("data", name + ".json").read_text(encoding="utf-8"))

case = load("cases")["cleaner"]
docs, sources, services = load("documents"), load("sources"), load("services")
print(case["question"], case["answer"], case["stop"], sep="\n")
for item in case["steps"]:
    print(docs[item["document"]]["title"], item["text"])
for ref in case["refs"]:
    print(sources[ref]["title"], sources[ref]["url"])
print(services[case["service"]]["url"])
```

## Local use

Use Python 3.9 or newer. Run `python3 -B tools/build.py --check` to verify generated files and `python3 -B tools/check.py` to validate relationships, URLs and exports. To rebuild after editing the source data or reader template, run `python3 -B tools/build.py`. To test search ranking with Node.js 18 or later, run `node tools/search.test.js`. Only this optional test needs Node.js. The offline reader is the generated **guide.html** in the repository root. Use the top-level ZIP to keep the links between local files.

For search, join `cases[case_id].steps[].document` to the keys of `documents`. Resolve reference IDs in `sources` and links in `services`. Keep the answer, scope, limitations and review date together. The review date is a snapshot, not a validity period.
