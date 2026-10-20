# PIX

PIX — независимая Python-библиотека для художественной обработки фотографий с помощью Pillow. Она содержит перенесённый пайплайн пикселизации, градаций серого, коррекции тона, текстуры, дизеринга и цветового тонирования.

## Установка

Требуется Python 3.13+ и Poetry.

```bash
poetry install
```

## Пример

```python
from pix import LILAC_PIXEL_PRESET, process_photo_file

process_photo_file("photo.jpg", "result.jpg", preset=LILAC_PIXEL_PRESET)
```

Для обработки уже открытого `PIL.Image.Image` используйте `process_photo(image, preset=...)`.

Для пакетной обработки в ретро-пиксельной сиреневой палитре:

```bash
pix ~/timelapse/archive \
  --preset lilac_pixel \
  --output ~/timelapse/processed_lilac \
  --skip-existing
```

Для более крупной пиксельной сетки с той же палитрой используйте
`--preset lilac_chunky`. Итоговое разрешение фотографии при этом не меняется.

Чтобы обработать одну фотографию всеми доступными пресетами и собрать контактный лист:

```bash
pix compare samples/original.jpg --output samples/comparison
```

Команда сохраняет копию оригинала, отдельный JPG для каждого пресета и общий
`comparison.jpg` с подписанными миниатюрами.

## Тесты

```bash
poetry run pytest
```

## Планы

Следующие этапы — пакетная обработка фотографий таймлапса и дополнительные художественные пресеты. Интеграция с хранилищем, планировщиком и создание видео в текущую версию не входят.
