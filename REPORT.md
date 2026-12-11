# Практика 1. Генераторы статических сайтов для публикации результатов исследований

## Ход работы

Сайт демонстрирует обработку синтетических измерений задержки. Python группирует записи CSV по числу воркеров, рассчитывает среднее, формирует таблицу Markdown и график SVG. На сайте опубликованы формула, методика, результаты и метки происхождения данных.

Для локальной проверки установлены CPython 3.14.10, pip 26.3.1 и virtualenv 21.17.3. В проекте создано окружение .venv, отдельно проверено создание окружения через virtualenv. Версии пакетов зафиксированы в requirements.txt. Команды для повторения приведены в README. Предпросмотр запущен через mkdocs serve. Локальный HTTP-запрос подтвердил контрольную строку, а индекс поиска содержит обе страницы.

MkDocs Material выбран за прямую сборку Markdown и локальный поиск. use_directory_urls выключен, чтобы ссылки вели к конкретным HTML-файлам даже при размещении в подкаталоге. SITE_URL задаёт внешний адрес для каждого хоста. Формулы размечены через Arithmatex и рисуются MathJax из файлов сайта. Шрифты Google отключены. Зависимость от CDN перенесена на этап сборки, скачанный MathJax проверяется по SHA-256. Проверили в Chrome через локальный сервер, который запрещал внешние источники скриптов, стилей, шрифтов, изображений и сетевых запросов политикой CSP. Формула отрисовалась, запрос «задержк» нашёл главную страницу.

### Публикация

В workflow сборка выполняется для push и pull request, а публикация артефакта разрешена только с main. GitHub Pages получает отдельный артефакт site. Разрешения pages: write и id-token: write выдаются только задаче deploy. При публикации через ветку gh-pages, напротив, сборщик записывает файлы в Git-ветку хостинга и ему требуется право записи в репозиторий. После деплоя workflow ищет контрольную строку в HTTP-ответе. Для Helios выполняется отдельная строгая сборка с собственным SITE_URL. Файлы доставляются по rsync через SSH в public_html/study-pyweb. Ключ проверяется по known_hosts, а ключу выкладки разрешён только rsync на запись в этот каталог.

Локальные журналы успешной сборки и контролируемого падения находятся в evidence/.

- [Репозиторий](https://github.com/gmorong/study-pyweb) и [пайплайн](https://github.com/gmorong/study-pyweb/blob/main/.github/workflows/pages.yml).
- [GitHub Pages](https://gmorong.github.io/study-pyweb/) и [Helios ИТМО](https://se.ifmo.ru/~s507152/study-pyweb/) ответили HTTP 200 и вернули контрольную строку.
- [Запуск с публикацией на обе площадки](https://github.com/gmorong/study-pyweb/actions/runs/48782843682) и [запуск с битой ссылкой](https://github.com/gmorong/study-pyweb/actions/runs/48782848835).

| Шаг запуска после изменения CSV | Время |
| --- | ---: |
| Строгая сборка для Pages по журналу MkDocs | 0,25 с |
| Строгая сборка для Helios по журналу MkDocs | 0,25 с |
| Публикация Pages, шаг deploy-pages | 45 с |
| Доставка на Helios и проверка HTTP | около 5 с |

![Успешная тестовая сборка и выкладка на две площадки](evidence/ci-success.png)

![Сборка остановилась из-за отсутствующей страницы](evidence/ci-failure.png)

В [видеоматериале курса](https://disk.yandex.ru/i/RRaTxrn5psk7ZQ) показаны репозиторий, локальная сборка статического контента и публикация в GitHub Pages. В этой работе тот же путь пройден с MkDocs, артефактом Pages и отдельной выкладкой на Helios.

## Исследовательское задание T2. Как доставлять результаты вычислений на сайт

| Способ | Что попадает на сайт | Где уместен | Что нужно контролировать |
| --- | --- | --- | --- |
| Ручной экспорт графика | PNG или SVG, сохранённый исследователем | Снимок готового результата | Изменение данных само по себе ничего не обновляет. Сохранять файл вместе с метаданными запуска |
| nbconvert | Исполненный ipynb, HTML или экспорт в Markdown | Уже есть Jupyter-ноутбук и нужен повторяемый линейный запуск | Окружение ядра, пути к данным, ошибки ячеек и таймаут. Кэш можно организовать внешней задачей |
| MyST-NB | Результаты ячеек внутри документации Sphinx | Научная документация и существующие notebooks | Режим execution_mode=cache использует jupyter-cache. Внешние входные CSV учитывать отдельно |
| Quarto | Графики, таблицы и текст из проекта .qmd или ipynb | Исследовательская статья с перекрёстными ссылками, библиографией и PDF | Режимы cache и freeze различаются. При изменении внешних данных может понадобиться явное обновление результатов |
| papermill | Исполненный ноутбук на каждый набор параметров | Серии экспериментов, несколько вариантов модели | Нужен отдельный шаг экспорта для SSG. Имена файлов и метаданные должны однозначно связываться с параметрами |
| Python и Makefile | Markdown, CSV, SVG или другие готовые файлы | Простые расчёты и произвольный SSG | В ключ кэша включать код, данные и зависимости вычисления. Держать сырые данные отдельно от сгенерированных файлов |

Документация: [nbconvert](https://nbconvert.readthedocs.io/en/latest/execute_api.html), [MyST-NB](https://myst-nb.readthedocs.io/en/latest/computation/execute.html), [Quarto](https://quarto.org/docs/projects/code-execution.html), [papermill](https://papermill.readthedocs.io/en/latest/usage-execute.html).

В CI выгодны вычисления, которые предсказуемо укладываются в бюджет каждого push и используют ресурсы стандартного раннера. Для проекта разумный рабочий порог составляет пять минут на холодный расчёт. Это выбранный бюджет обратной связи. Документированный максимум GitHub-hosted job составляет шесть часов. GitHub Free включает 2 000 минут в месяц для приватных репозиториев и 10 ГБ кэша на репозиторий по умолчанию. На обычном облачном Linux-раннере не следует рассчитывать на GPU. Публикуемый сайт GitHub Pages ограничен 1 ГБ. Кэш CI может вытесняться, поэтому первичные результаты долгих экспериментов следует хранить отдельно. [Лимиты Actions](https://docs.github.com/en/actions/reference/limits), [лимиты Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

Если нужен GPU, защищённый датасет, длительный прогон или крупные артефакты, вычисления запускаются отдельно. В CI передаются готовые артефакты и манифест с коммитом кода, версией и SHA-256 данных, параметрами, seed, временем, версиями окружения и SHA-256 результатов. Сборка сверяет хеши, затем публикует манифест рядом с графиками. Открытая версия содержит только разрешённые к публикации агрегаты.

## Практическое задание P3. Автоматическое обновление результатов

Makefile вызывает эксперимент до строгой сборки. В кэше хранятся таблица и SVG с ключом из хешей CSV и скрипта. Зависимостей вычисления за пределами стандартной библиотеки Python нет. Дата, хеш коммита и хеш датасета каждый раз заново записываются на страницу.

В локальной копии заменили одно измерение для четырёх воркеров с 60 на 48 мс. Среднее изменилось с 59,33 до 55,33 мс, скрипт воспроизвёл промах кэша. Затем изменение отправили в main. [Запуск с новым CSV](https://github.com/gmorong/study-pyweb/actions/runs/48783005442) пересчитал график, опубликовал обе версии сайта, и обе площадки показали 55,33 мс и коммит 39d543e. Предыдущая публикация показывала 59,33 мс.

| Измерение | Результат |
| --- | ---: |
| Скрипт с пересчётом, медиана 10 процессов | 49,11 мс |
| Скрипт с готовым кэшем, медиана 10 процессов | 47,32 мс |
| Полная локальная сборка с пересчётом и загрузкой MathJax | 1,33 с |
| Полная локальная сборка с готовым кэшем и загрузкой MathJax | 1,23 с |
| HTML главной страницы | 13 271 Б |
| HTML страницы результатов | 13 622 Б |
| MathJax, без сетевого сжатия | 2 108 580 Б |
| Разница медиан скрипта с пересчётом и с кэшем | 1,79 мс |

Время полного make включает сеть. Вклад кэша оценивается по медианам отдельного скрипта. Кэш полезнее при дорогостоящем вычислении.

## Отладка

| Ошибка | Гипотеза | Проверка | Решение |
| --- | --- | --- | --- |
| uv сообщил Failed to download с releases.astral.sh | Загрузка с начального адреса недоступна на текущем маршруте | uv повторил получение того же релиза из GitHub | Установка завершилась через резервный адрес, версия Python проверена |
| zsh: parse error near time | В zsh присваивание PATH перед ключевым словом time не распарсилось | Вынесли PATH в отдельный export и повторили команду | Для замеров применён /usr/bin/time -p |
| curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL со страницы GitHub Pages | Разрыв TLS на текущем сетевом маршруте | Следующий запрос к тому же сайту получил опубликованный результат | Повторили проверку. HTTP 200 и контрольная строка подтверждены |
| MkDocs: target is not found among documentation files, Aborted with 1 warnings in strict mode | Относительная ссылка указывает на отсутствующую страницу | Контролируемо добавили missing-demo.md как цель ссылки и получили код выхода 1 | Вернули исходный Markdown и повторили строгую сборку |

## Вывод

Для небольших CPU-экспериментов подходит отдельный Python-скрипт с зафиксированными входами, MkDocs Material и публикация проверенного статического артефакта. Для моей магистерской по анализу журналов веб-приложений этот стек подходит для открытой публикации обезличенных графиков, параметров опыта и таблиц качества детекторов. Сырые журналы с ограниченным доступом остаются в исследовательском хранилище. Для статей с библиографией, перекрёстными ссылками и выпуском PDF разумно сравнить проект с Quarto. Для больших вычислений оставляем в CI проверку манифеста и сборку сайта, а сами расчёты переносим в специализированную среду.

## Приложение. YAML пайплайна

Текст workflow, который собирает сайт и выкладывает его на GitHub Pages и Helios.

```yaml
name: Сборка и публикация результатов
on:
  push:
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09 # v5
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6
        with:
          python-version-file: .python-version
          cache: pip
      - run: python -m pip install -r requirements.txt
      # В кэше лежат вычисленные таблица и график. Изменение кода или CSV меняет ключ.
      - uses: actions/cache@0057852bfaa89a56745cba8c7296529d2fc39830 # v4
        with:
          path: .cache
          key: experiment-${{ hashFiles('experiment.py', 'data/latency.csv') }}
      - run: make build
        env:
          SITE_URL: https://gmorong.github.io/study-pyweb/
      - uses: actions/upload-pages-artifact@7b1f4a764d45c48632c6b24a0339c27f5614fb0b # v4
        if: github.event_name != 'pull_request' && github.ref == 'refs/heads/main'
        with:
          path: site
  # Артефакт можно публиковать только из main.
  github-pages:
    if: github.event_name != 'pull_request' && github.ref == 'refs/heads/main'
    needs: build
    runs-on: ubuntu-latest
    concurrency: github-pages
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deploy.outputs.page_url }}
    steps:
      - uses: actions/deploy-pages@d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e # v4
        id: deploy
      - run: curl --fail --silent --show-error "${PAGE_URL}" | grep -F 'PYWEB-LATENCY-EXPERIMENT'
        env:
          PAGE_URL: ${{ steps.deploy.outputs.page_url }}
  # На второй площадке свой базовый URL и отдельный секрет SSH.
  helios:
    if: github.event_name != 'pull_request' && github.ref == 'refs/heads/main' && vars.HELIOS_SITE_URL != ''
    needs: build
    runs-on: ubuntu-latest
    concurrency: helios
    environment: helios
    steps:
      - uses: actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09 # v5
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6
        with:
          python-version-file: .python-version
          cache: pip
      - run: python -m pip install -r requirements.txt
      - run: make build
        env:
          SITE_URL: ${{ vars.HELIOS_SITE_URL }}
      - name: Доставка на Helios и проверка HTTP
        env:
          HELIOS_KEY: ${{ secrets.HELIOS_KEY }}
          HELIOS_KNOWN_HOSTS: ${{ vars.HELIOS_KNOWN_HOSTS }}
          HELIOS_TARGET: ${{ vars.HELIOS_TARGET }}
          HELIOS_PORT: ${{ vars.HELIOS_PORT }}
          SITE_URL: ${{ vars.HELIOS_SITE_URL }}
        run: |
          set -euo pipefail
          : "${HELIOS_KEY:?Нужен ключ деплоя}"
          : "${HELIOS_KNOWN_HOSTS:?Нужен проверенный ключ хоста}"
          [[ "$HELIOS_TARGET" =~ ^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+:[.]$ ]]
          [[ "$HELIOS_PORT" =~ ^[0-9]+$ ]]
          ssh_dir=$(mktemp -d)
          trap 'rm -rf "$ssh_dir"' EXIT
          chmod 700 "$ssh_dir"
          install -m 600 /dev/null "$ssh_dir/key"
          printf '%s\n' "$HELIOS_KEY" > "$ssh_dir/key"
          printf '%s\n' "$HELIOS_KNOWN_HOSTS" > "$ssh_dir/known_hosts"
          rsync -rlt \
            -e "ssh -p $HELIOS_PORT -i $ssh_dir/key -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$ssh_dir/known_hosts" \
            site/ "$HELIOS_TARGET"
          curl --fail --silent --show-error --retry 3 "$SITE_URL" > "$ssh_dir/response"
          grep -F 'PYWEB-LATENCY-EXPERIMENT' "$ssh_dir/response"
```
