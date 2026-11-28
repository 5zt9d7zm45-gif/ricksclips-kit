# RicksClips Kit — как делать короткие ролики в стиле RicksClips3000

Плоские 2D-мультяшные персонажи, вклеенные в настоящие 3D-сцены. Оригинальная английская озвучка, субтитры по одному слову, 1080×1920 @ 30 fps, 56–78 секунд.

## Что внутри

| Файл | Что это |
|---|---|
| `MASTER_ALGORITHM.md` | Полная спецификация: формат, измеренные параметры света/контраста/теней/камеры/склеек, шаблоны промптов, раскадровка и тайминг, свет и тени, эффекты, субтитры, звук, пайплайн сборки, QC-чеклист, готовый промпт |
| `MASTER_ALGORITHM_RIKSCLIPS.pdf` | То же самое одним PDF (47 страниц) + 20 референс-листов по 30 кадров. Этот файл можно просто кинуть в Claude |
| `reference_sheets/` | 20 контактных листов (по 30 кадров каждого ролика, интервал 2.5 с) — визуальный референс стиля |
| `scripts/measure_shots_lighting.py` | Покадровый анализ ролика на 30 fps: яркость, контраст, доли теней и светов, насыщенность, движение камеры, длительность планов |
| `scripts/build_pdf.py` | Сборка PDF-версии спецификации из Markdown + референсов |

## Как пользоваться

### Вариант 1. Claude.ai (самый простой)

1. Открыть новый чат на claude.ai.
2. Перетащить `MASTER_ALGORITHM_RIKSCLIPS.pdf` в чат.
3. Написать:

```
Сделай ролик на тему «<ТЕМА>». Сценарий — <ТЕКСТ ИСТОЧНИКА>.
Строго по MASTER_ALGORITHM.pdf, референсы — в приложении.
Выдай: сценарий на 140–170 слов, таблицу планов (t_start | t_end | слово | план | описание 3D-сцены | камера | источник света),
промпты под каждый кадр и промпты 2D-персонажей, чек-лист с цифрами для проверки после рендера.
```

### Вариант 2. Claude Code / репозиторий

```bash
git clone https://github.com/5zt9d7zm45-gif/ricksclips-kit.git
cd ricksclips-kit
```

Затем в Клоде: «прочитай MASTER_ALGORITHM.md, изучи reference_sheets/ и сделай ролик на тему X».

### Вариант 3. Без GitHub вообще (самый быстрый)

Репозиторий публичный, так что Claude может забрать всё сам по ссылкам:

- PDF спецификации с референсами: https://raw.githubusercontent.com/5zt9d7zm45-gif/ricksclips-kit/main/MASTER_ALGORITHM_RIKSCLIPS.pdf
- Текст спецификации: https://raw.githubusercontent.com/5zt9d7zm45-gif/ricksclips-kit/main/MASTER_ALGORITHM.md
- Инструкция для Claude Code: https://raw.githubusercontent.com/5zt9d7zm45-gif/ricksclips-kit/main/CLAUDE.md
- Один контактный лист (заменить номер и id): https://raw.githubusercontent.com/5zt9d7zm45-gif/ricksclips-kit/main/reference_sheets/01_R-mWVMM-LAs_sheet.jpg

В чате Claude напиши: «Скачай и изучи https://raw.githubusercontent.com/5zt9d7zm45-gif/ricksclips-kit/main/CLAUDE.md и PDF по ссылке из него, затем сделай ролик на тему X».

## Ключевые параметры (измерено по 20 роликам)

- 1080×1920 @ 30 fps, длительность 56–78 с (медиана 63 с)
- склейок медиана 12 на ролик, темп 11.6 cut/min, длина плана медиана 4.25 с
- яркость медиана 112/255, тени 3.6 %, пересветы 2.1 %, насыщенность 68
- субтитры строго по одному слову, английский оригинал

## Прямые ссылки на файлы (если клон недоступен)

- PDF: https://ricksclips-kit.spru.site/MASTER_ALGORITHM_RIKSCLIPS.pdf
- Markdown: https://ricksclips-kit.spru.site/MASTER_ALGORITHM.md
- Референс-листы: https://ricksclips-kit.spru.site/sheets/
