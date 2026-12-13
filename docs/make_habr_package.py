"""Собирает пакет для публикации на Хабре: статья + картинки в одной папке.

Хабр принимает markdown, но картинки надо загружать через его собственный
редактор. Поэтому кладём рядом: habr-article.md и три PNG с теми же именами,
что в ссылках статьи — editor подставит их по порядку.
"""
import os
import shutil
import zipfile

DOCS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DOCS, "habr-package")
ART = os.path.join(DOCS, "habr-article.md")

IMAGES = ["habr-log.png", "habr-tray.png", "habr-window.png"]

if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

shutil.copy(ART, os.path.join(OUT, "habr-article.md"))
for name in IMAGES:
    src = os.path.join(DOCS, name)
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, name))
        print("добавлено:", name, "%.0f КБ" % (os.path.getsize(src) / 1024))

# README для самого себя: что с этим делать
with open(os.path.join(OUT, "КАК-ОПУБЛИКОВАТЬ.txt"), "w", encoding="utf-8") as f:
    f.write("""ПУБЛИКАЦИЯ НА ХАБРЕ
===================

1. Откройте https://habr.com/ru/articles/add/
2. Заголовок: "Пишем индикатор скорости LLM в системном трее Windows"
3. Режим редактора: "Markdown" (кнопка переключения над полем ввода)
4. Скопируйте всё из habr-article.md и вставьте в поле
5. Картинки: Хабр НЕ подхватывает локальные ссылки вида ![alt](file.png).
   Вставьте их вручную через кнопку загрузки изображения в тех же местах:
     - habr-log.png    -> после абзаца про каталоги логов
     - habr-tray.png   -> после таблицы цветов значка
     - habr-window.png -> в начале раздела "Что в итоге"
6. Хабы: "Разработка" и "Искусственный интеллект" (или "Машинное обучение")
7. Теги: python, windows, llm, llama.cpp, системный трей
8. Превью-картинка: habr-window.png (или habr-tray.png, если нужна яркая)
9. Публикация: лучше "Черновик" и перечитать, потом публиковать.

ПРОВЕРЬТЕ ПЕРЕД ПУБЛИКАЦИЕЙ:
- правила Хабра про самопиар: статья техническая, ссылки только в конце
- в тексте нет обещаний, которых проект не выполняет
- ссылки на репозиторий и релиз работают
""")

# zip для переноса
zip_path = os.path.join(DOCS, "habr-package.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _dirs, files in os.walk(OUT):
        for fn in files:
            full = os.path.join(root, fn)
            z.write(full, os.path.relpath(full, OUT))

print("\nпапка:", OUT)
print("архив:", zip_path, "%.0f КБ" % (os.path.getsize(zip_path) / 1024))
print("файлы в пакете:", sorted(os.listdir(OUT)))
