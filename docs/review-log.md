# Журнал рев'ю

## ЛР3

Таблиці ротації рев'ю на 2026-12-12 у репозиторії курсу не було, тому за правилом кроку 6 я взяв обидва запасні pull request курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу. Найважливіше: зріз `items[offset:limit]` робить порожньою кожну сторінку після першої, і тести цього не ловлять, бо перевіряють `total >= 0`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу. Найважливіше: PATCH на неіснуючий `id` створює запис замість 404, і це повна заміна запису, не часткове оновлення.
