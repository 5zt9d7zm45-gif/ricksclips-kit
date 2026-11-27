# Runway: генерация планов RicksClips

Генерирует кадры и клипы по шаблонам из `MASTER_ALGORITHM.md` §3 через Runway API (поверхность **Models**, Python SDK `runwayml`).

Для каждого плана:
1. `gen4_image` создаёт вертикальный ключевой кадр 1080:1920: плоский 2D-персонаж в 3D-сцене. Если у персонажа есть референс, он передаётся по `@Tag`.
2. `image_to_video` оживляет этот кадр. По умолчанию это `veo3.1_fast` в 1080:1920 без звука; можно выбрать `gen4.5` или `gen4_turbo` в 720:1280.
3. Файлы скачиваются в `out/<title>/` вместе с `manifest.json`. Ссылки Runway живут 24–48 ч.

Озвучка, субтитры и склейка остаются за пайплайном из §10.

## Запуск

```bash
pip install -r runway/requirements.txt
export RUNWAYML_API_SECRET=...      # ключ с dev.runwayml.com, не коммитить
cd runway
python generate_shots.py shots.example.json --dry-run          # промпты и оценка кредитов, без API
python generate_shots.py shots.example.json --images-only      # только ключевые кадры (8 кр./шт.)
python generate_shots.py shots.example.json --only 01_hook     # один план целиком
python generate_shots.py shots.json --video-model gen4_turbo   # дешевле, 720:1280
```

## Формат shots.json

См. `shots.example.json`:

- `characters.<Tag>.description` — описание персонажа.
- `image` — путь или URL к листу персонажа (необязательно). Это 3–16 символов, латиница/цифры/`_`, с буквы.
- `shots[]` — `id`, `seconds`, `scene`, `light`, `character` (Tag или null), `pose`, `camera`.

Длительность округляется до допустимой для модели: veo3.1_fast — 4/6/8 с, gen4.5/gen4_turbo — 2–10 с.

## Цены (кредит = $0.01)

| Модель | Цена |
|---|---|
| gen4_image 1080p | 8 / кадр |
| veo3.1_fast (без звука) | 10 / с |
| gen4.5 | 12 / с |
| gen4_turbo | 5 / с |

Ролик из 12 планов по ~5 с на veo3.1_fast стоит ≈ 12×8 + 60×10 ≈ 700 кредитов (≈ $7). Перед запуском всегда смотрите `--dry-run`. Задачи, отклонённые модерацией, тоже списывают кредиты.

Документация: https://docs.dev.runwayml.com/llms.txt
