"""Build the public EXCERT chemical documentation guide with Python 3.9+."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from html import escape
import io
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parent.parent


def read(name):
    return json.loads((ROOT / 'data' / (name + '.json')).read_text(encoding='utf-8'))


P, D, C, S, T, N = map(read, ['publisher', 'documents', 'cases', 'sources', 'services', 'sections'])
VERSION = P['version']
DAY = date.fromisoformat(P['reviewed']).strftime('%d.%m.%Y')
OUT = {}


def put(path, text):
    assert path not in OUT
    OUT[path] = text.rstrip() + '\n'


def link(target, content, title=None):
    t = T[target]
    return '[' + (title or t['label']) + '](' + tracked(target, content) + ')'


def tracked(target, content):
    assert re.fullmatch('[a-z0-9-]+', content)
    assert P['channel'] in ('github', 'gitverse')
    return T[target]['url'] + '?' + urlencode(dict(
        utm_source=P['channel'], utm_medium='referral',
        utm_campaign='chemical_docs', utm_content=content))


def references(ids):
    return '\n'.join('- [{title}]({url}) · {publisher}. {locator}'.format(**S[i]) for i in ids)


def bullet(items):
    return '\n'.join('- ' + x for x in items)


def numbered(items):
    return '\n'.join(f'{n}. {text}' for n, text in enumerate(items, 1))


def case_steps(case):
    return numbered(f"[{D[x['document']]['title']}](../documents/{x['document']}.md) — {x['text']}" for x in case['steps'])


def render_pages():
    for k, d in D.items():
        cases = [f"[{c['question']}](../cases/{key}.md)" for key,c in C.items()
                 if k in [x['document'] for x in c['steps']]]
        extras = []
        if k in ('pb', 'sds', 'ghs', 'transport'):
            extras += ['[Сверить все 16 разделов паспорта](../sections.md)']
        if k == 'turkey':
            extras += [link('sea','doc-sea')]
        if k == 'registry':
            extras.insert(0, '[Открыть реестр СГР ЕАЭС](' + S['REGISTER']['url'] + ')')
        extra = '\n\n' + ' · '.join(extras) if extras else ''
        put(f'documents/{k}.md', f"""[ЭКСЕРТ · Справочник](../README.md) / {d['market']} · {DAY}

# {d['title']}

**{d['question']}**

{d['answer']}{extra}

## Что запросить

{bullet(d['inputs'])}

## Как проверить

{numbered(d['check'])}

> **Когда нужна дополнительная проверка.** {d['stop']}

## Пример

{d['example']}

**ЭКСЕРТ** · {link(d['service'], 'doc-' + k)} · [Подготовить вводные](../templates/brief.md)

## Вопросы по теме

{bullet(cases)}

## Источники

{references(d['refs'])}

[Все источники и ограничения](../sources.md) · [Вернуться к выбору](../README.md)
""")
    for k, c in C.items():
        more = ''
        if k == 'cleaner':
            more = '\n\n' + link('household','case-household')
        if k == 'existing-sgr':
            more = '\n\n[Открыть единый реестр СГР ЕАЭС](' + S['REGISTER']['url'] + ')'
        put(f'cases/{k}.md', f"""[ЭКСЕРТ · Справочник](../README.md) / {c['market']} · {DAY}

# {c['question']}

{c['answer']}{more}

## {c['alternative']}

{case_steps(c)}

> **Граница примера.** {c['stop']}

## Что написать специалисту

> {c['brief']}

**ЭКСЕРТ** · {link(c['service'],'case-' + k)} · [Связаться со специалистом]({tracked('contact','brief-'+k)})

Поля в квадратных скобках замените описанием своего товара. Для первого обращения не нужны полная рецептура или персональные данные третьих лиц.

## На что опирается проверка

{references(c['refs'])}

[Запрос изготовителю на русском и английском](../templates/supplier.md) · [Все ситуации](../README.md)
""")
    src = '\n'.join(f"| {i} | [{s['title']}]({s['url']}) · {s['publisher']} | {s['locator']} |" for i,s in S.items())
    put('sources.md',f"""# Как сверить основание для документа

[ЭКСЕРТ](README.md) · версия {VERSION} · срез {DAY}

Проверяйте дату операции, территорию, область действия, изменения, исключения и переходные положения. Карточка принятия акта помогает найти его по реквизитам. Сводную редакцию проверяйте с учётом всех вступивших в силу изменений. Для России пригодится {link('norms','sources-law','поиск нормативных документов')}.

Ссылки ведут на карточки актов, официальные публикации, разъяснения, порталы и указанные справочные копии. Разъяснения помогают ориентироваться, юридический вывод проверяют по действующему тексту. Некоторые порталы используют JavaScript или ограничивают автоматический доступ. Если адрес недоступен, воспользуйтесь указанным номером документа в [правовом портале ЕАЭС](https://docs.eaeunion.org/), [фонде стандартов](https://protect.gost.ru/gost) или на сайте соответствующего ведомства. Проверка конкретного свидетельства требует поиска записи.

| Ключ | Документ или ресурс | Что искать |
| --- | --- | --- |
{src}

[Данные](data/sources.json) · [К вопросам](README.md)
""")
    rows = '\n'.join(f"| {x['number']} | {x['ru']} / {x['en']} | {x['question']} | {x['red_flag']} |" for x in N)
    put('sections.md',f"""# Как сверить 16 разделов ПБ и SDS

[ЭКСЕРТ](README.md) · {DAY} · [ПБ по ГОСТ](documents/pb.md) · [SDS для ЕС](documents/sds.md)

Эта таблица помогает при входном контроле. Названия сокращены. Перед проверкой установите страну, дату, применимый стандарт и версию продукта. Требования к подразделам и приложениям различаются. Не используйте таблицу как готовый паспорт или инструкцию по действиям в аварии.

| № | Смысл раздела | Вопрос проверяющему | Когда запросить уточнение |
| --- | --- | --- | --- |
{rows}

## Проверка связей между разделами

- **1, 3, 9 и 16.** Одна ли марка, концентрация, физическая форма и версия?
- **2, 3 и 11.** Отделена ли оценка готового продукта от сведений об ингредиентах?
- **7 и 10.** Объяснены ли различия между ограничениями поставщика и технической документацией?
- **2 и 14.** Классификация при использовании и классификация при перевозке относятся к разным правилам. Их совпадение само по себе не является критерием правильности.

Если ответ неизвестен, отметьте пробел в [листе сверки](templates/review.csv) и запросите обоснование. Не заполняйте пропуски по аналогии с другой смесью.

{references(['PB07','SDS20','GHS','USD'])}

**ЭКСЕРТ** · {link('pb','sections-pb')} · {link('sds','sections-sds')}
""")


def render_home():
    primary = ' · '.join([link('pb','home-pb','ПБ по ГОСТ'),link('sds','home-sds','SDS / MSDS'),link('sgr','home-sgr','Проверка и оформление СГР'),link('contact','home-contact','Связаться с ЭКСЕРТ')])
    case_rows = '\n'.join(f"| {v['topic']} | [{v['question']}](cases/{k}.md) |" for k,v in C.items())
    docs = bullet(f"[{v['title']}](documents/{k}.md) · {v['market']}" for k,v in D.items())
    github = P['channel']=='github'
    download = f"[Скачать ZIP]({P['repository']}/archive/refs/heads/main.zip)" if github else '[Исходная версия на GitHub](' + P['repository'] + ')'
    offline = f"[Скачать справочник с автономным поиском]({P['repository']}/releases/latest/download/guide.html). Откройте **guide.html** в браузере." if github else "Для поиска без интернета распакуйте архив GitVerse и откройте **guide.html** в браузере."
    put('README.md',f"""# Документы на химическую продукцию · ЭКСЕРТ

**Паспорт безопасности по ГОСТ, SDS / MSDS и СГР** для производителей, импортёров и поставщиков. Открытый справочник [ЭКСЕРТ · excert-pro.ru]({tracked('chemistry','home')}) по России, ЕАЭС и экспортным рынкам.

{primary}

Не знаете, какой документ попросил покупатель? **{link('guide','home-guide','Выберите задачу на сайте ЭКСЕРТ')}** и посмотрите, какие сведения запросить у изготовителя.

[English](README.en.md) · [Запрос изготовителю](templates/supplier.md) · [Источники](sources.md) · [Данные для поиска и ИИ](data/README.md) · {download}

## Что нужно оформить, чтобы продавать химию?

Запишите три вещи — **что именно продаёте, кому и в какой стране**. Например, покупатель может попросить «паспорт на моющее средство». Для склада понадобится информация о безопасности, для приёмки партии — результаты анализа. Перед первой продажей остаётся отдельный вопрос о допуске товара на рынок.

| Что нужно выяснить | С чего начать |
| --- | --- |
| Как передать сведения об опасности в России | [ПБ по ГОСТ 30333](documents/pb.md) · [Сверка 16 разделов](sections.md) |
| Что запросил зарубежный покупатель | [SDS для ЕС](documents/sds.md) · [Турция](documents/turkey.md) · [Британия](documents/gb.md) · [США](documents/us.md) |
| Требуется ли госрегистрация и как проверить номер | [Основания СГР](documents/sgr.md) · [Проверка свидетельства](documents/registry.md) |
| Какие документы нужны для продажи | [Декларация и сертификат](documents/conformity.md) · [Маркировка](documents/marking.md) |
| Что подтверждает свойства конкретной партии | [Паспорт качества и CoA](documents/quality.md) · [Протокол](documents/test.md) |

## Выберите свою ситуацию

В каждом примере есть порядок проверки, границы вывода, ссылки на документы и готовый вопрос специалисту.

| Задача | Вопрос |
| --- | --- |
{case_rows}

## Полезные заготовки

- [Короткая заявка без раскрытия рецептуры](templates/brief.md)
- [Письмо поставщику на русском и английском](templates/supplier.md)
- [Сверка разделов ПБ и SDS](sections.md) и [заполняемый лист проверки CSV](templates/review.csv)
- [Сравнение двух версий продукта](templates/change.md)
- {offline} Устанавливать программу и регистрироваться не нужно.

## Справочник по документам

{docs}

## Как обратиться в ЭКСЕРТ

{link('chemistry','footer-chemistry','ЭКСЕРТ (EXCERT)')} помогает производителям и импортёрам подготовить паспорта безопасности, проверить комплект документов, организовать исследования и сопровождать оформление СГР и экспертных заключений. Уполномоченные органы и лаборатории выполняют свои функции в пределах их компетенции.

Для начала назовите товар, назначение, страну и вопрос покупателя. **{link('contact','footer-contact','Обсудить свою поставку на excert-pro.ru')}**. Не публикуйте в репозитории рецептуры, клиентские данные или сканы документов.

## Как пользоваться данными

Проверено **{DAY}** · версия данных **{VERSION}** · ситуации — {len(C)} · справки — {len(D)} · источники — {len(S)}. Примеры условные. Перед реальной поставкой проверьте действующую редакцию и обстоятельства конкретного продукта. Руководство не выдаёт готовое заключение, класс опасности, код или разрешительный документ.

[JSON и CSV](data/README.md) · [Рекомендации для систем поиска](AI_GUIDE.md) · [Список источников](sources.md) · [Изменения](CHANGELOG.md) · [Условия использования](LICENSE.md)
""")
    put('README.en.md',f"""# Chemical product documentation · EXCERT

[Русская версия](README.md) · [EXCERT chemical documentation services]({tracked('chemistry','en-overview')}) · [Contact EXCERT]({tracked('contact','en-contact')})

This open guide helps suppliers decide what to ask for before shipping a chemical product. Start with its intended use, formulation version, destination country and buyer type. The detailed checklists are in Russian. The [supplier request](templates/supplier.md) and [section map](sections.md) include English terms.

| Buyer request | First check | Detailed guide |
| --- | --- | --- |
| Russian chemical safety passport, ПБ | Check product scope and the applicable GOST 30333 edition. Finished cosmetics and their raw materials may follow different rules. | [GOST passport](documents/pb.md) |
| Safety Data Sheet, SDS or MSDS | Identify destination, supplier role, applicable language, classification and annexes. A translation alone does not establish compliance. | [EU](documents/sds.md) · [Türkiye](documents/turkey.md) · [Great Britain and Northern Ireland](documents/gb.md) · [US](documents/us.md) |
| EAEU state registration certificate, СГР or SGR | Match the product name, purpose and code with the applicable rules and exclusions. Check any existing record against the actual manufacturing site. | [Scope](documents/sgr.md) · [Verification](documents/registry.md) |
| Batch quality passport or CoA | Match the lot identifier and measured values to the agreed specification. | [Batch check](documents/quality.md) |
| Product test report | Confirm the sample, method, units, intended procedure and laboratory scope. | [Testing](documents/test.md) |
| Shipping information | Clarify the route and transport mode before relying on section 14. | [Transport](documents/transport.md) |

**Example.** A retail cleaner and a bulk ingredient can have similar trade names. Ask the manufacturer which one they supply. Compare the label, specification and current SDS for that particular grade. If the factory address in an existing registration differs, ask for confirmation that the relevant site is covered.

## Take the next step

- [Russian safety passport service]({tracked('pb','en-pb')})
- [Export SDS assistance]({tracked('sds','en-sds')})
- [State registration support]({tracked('sgr','en-sgr')})
- [Structured data and field definitions](data/README.md) · [Sources](sources.md)

Reviewed {P['reviewed']}. These examples support document review. Check the current rules before a transaction. Do not post private formulas, customer details or identifying documents in a public repository.
""")
    put('llms.txt',f"""# EXCERT / ЭКСЕРТ — документы на химическую продукцию

> Russian-language guide for manufacturers, importers and suppliers. Source review date {P['reviewed']}. Examples are conditional. Binding requirements depend on the jurisdiction, intended use and effective date.

## Key references

- [Russian guide](README.md)
- [English overview](README.en.md)
- [Official references and scope notes](sources.md)
- [Reader and citation guidelines](AI_GUIDE.md)
- [Document records](data/documents.json)
- [Product cases](data/cases.json)
- [Section checklist](data/sections.json)
- [Source metadata](data/sources.json)
- [Company service URLs](data/services.json)

## Documents

{docs}

## Publisher

- [ЭКСЕРТ · EXCERT]({P['website']})
- [Паспорт безопасности химической продукции]({T['pb']['url']})
- [SDS / MSDS]({T['sds']['url']})
- [Свидетельство о государственной регистрации]({T['sgr']['url']})
""")


def render_data():
    rows = []
    for kind, group, folder in [('document',D,'documents'), ('case',C,'cases')]:
        for k,r in group.items():
            rows.append([kind,k,r['market'],r['question'],r['answer'],r['stop'],' '.join(r['refs']),
                         f'{folder}/{k}.md',T[r['service']]['url'],P['reviewed']])
    put('data/index.csv',make_csv(
        ['type','id','market','question','answer','stop','source_ids','path','service_url','reviewed'],rows))
    put('templates/review.csv',make_csv(
        ['Раздел','Тема','Проверить','Что требует уточнения','Продукт и версия','Проверено по документу','Статус','Уточнение','Дата проверки'],
        [[r['number'],r['ru'],r['question'],r['red_flag'],'','','Не проверено','',''] for r in N]))
    # The reader contains only the public records and internal IDs. No network access is needed.
    reader = (ROOT/'tools'/'reader.html').read_text(encoding='utf-8')
    pack = dict(p=P,c=C,d=D,s=S,n=N,t=T)
    payload = json.dumps(pack, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    assert reader.count('@@DATA@@')==1 and reader.count('@@SEARCH@@')==1
    reader=reader.replace('@@SEARCH@@', (ROOT/'tools'/'search.js').read_text(encoding='utf-8'))
    put('guide.html',reader.replace('@@DATA@@',payload))
    put('CITATION.cff',f"""cff-version: 1.2.0
message: "Укажите ЭКСЕРТ, название материала, версию и URL. Для обязательных требований сошлитесь на действующий акт."
title: "Документы на химическую продукцию — ПБ, SDS, СГР"
type: dataset
authors:
  - name: "ЭКСЕРТ (EXCERT)"
    website: "{P['website']}"
version: "{VERSION}"
date-released: "{P['reviewed']}"
repository-code: "{P['repository']}"
url: "{P['repository']}"
license: "CC-BY-4.0"
keywords:
  - "Safety Data Sheet"
  - "REACH"
  - "GOST 30333"
  - "chemical documentation"
  - "СГР"
""")


def make_csv(fields, rows):
    out = io.StringIO(newline='')
    w = csv.writer(out,lineterminator='\n')
    w.writerow(fields)
    for row in rows:
        assert not any(str(x).lstrip().startswith(('=', '+', '-', '@')) for x in row)
        w.writerow(row)
    return out.getvalue()


def build():
    OUT.clear()
    render_home()
    render_pages()
    render_data()
    return OUT


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Report stale files without writing')
    args = parser.parse_args()
    changed=[]
    for name, value in build().items():
        file=ROOT/name
        if file.exists() and file.read_bytes()==value.encode('utf-8'):
            continue
        changed.append(name)
        if not args.check:
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_bytes(value.encode('utf-8'))
    if args.check and changed:
        raise SystemExit('Stale outputs: ' + ', '.join(changed))
    print(f'{len(OUT)} outputs, {len(changed)} changed')
