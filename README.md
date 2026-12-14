# ЛР 4. Коэволюция стратегий игры «Три цвета»

Группа 527, N = 26, Q = 2, Y = 26, вариант 3.

В проекте две популяции обучаются играть друг против друга. Проверяется, удаётся ли снизить уязвимость итоговых стратегий, если часть текущих соперников заменить чемпионами прошлых поколений. На один запуск отведено 23 040 матчей.

[Заявка на проект](PROPOSAL.md) · [Отчёт](REPORT.md) · [Настройки](config.json) · [Демонстрация](DEMO.md)

## Проектирование решения

| Решение | Где разобрано в отчёте | Где реализовано |
|---|---|---|
| Правила игры, 12 генов стратегии и точная оценка 36 исходов | [Модель и кодирование](REPORT.md#проектирование-игры-и-стратегии) | [game.py](game.py) — `decode`, `Game.matches` |
| Две популяции по 32 особи, 6 встреч и 60 поколений | [Распределение бюджета](REPORT.md#как-распределён-бюджет) | [run.py](run.py) — `simulate` |
| До 3 из 6 соперников из архива последних 12 поколений | [Правило отбора соперников](REPORT.md#как-устроена-память-о-соперниках) | [run.py](run.py) — `opponents` |
| Турнир, элитизм, равномерное скрещивание и гауссовская мутация | [Выбор параметров](REPORT.md#отбор-скрещивание-и-мутация) | [run.py](run.py) — `breed` |
| Смесь чемпионов и точная проверка её уязвимости | [Итоговая стратегия](REPORT.md#как-получить-итоговую-стратегию) и [метрика](REPORT.md#проверка-качества-решения) | [game.py](game.py) — `StrategyAverage`, `Game.best_responses` |

В основной серии медианный разрыв лучших ответов составил **1,066** очка для текущих соперников и **1,458** для режима с архивом. Меньший разрыв означает, что игроки меньше выигрывают от одностороннего изменения своих стратегий.

## Установка

Проверено в Python 3.10, NumPy 1.24.4 и Matplotlib 3.5.2. Из каталога этой работы выполните команды для macOS или Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

В Windows PowerShell используйте `py -3.10 -m venv .venv` и `.venv\Scripts\Activate.ps1`. Для точного повторения записанной серии можно установить проверенные версии командой `python -m pip install numpy==1.24.4 matplotlib==3.5.2`.

## Запуск

```bash
python -m unittest -v
python run.py --method current --seed 2615 --runs 1 --out replay
python run.py --out reproduced
```

Первая команда выполняет четыре проверки. Вторая повторяет один запуск с итоговым разрывом 0,591. Третья воспроизводит все 30 запусков каждого метода с параметрами [config.json](config.json). Аргумент `--seed` задаёт первое целое число в серии. Папки `replay` и `reproduced` служат для локальной проверки. Время в секундах зависит от машины.

## Файлы результатов

| Файл основной серии | Содержимое |
|---|---|
| [runs.csv](results/runs.csv) | Итоговые метрики каждого запуска, число матчей и время |
| [summary.csv](results/summary.csv) | Лучшее, среднее, медиана, выборочное стандартное отклонение и худшее значение разрыва |
| [history.csv](results/history.csv) | Разрыв смеси (`score`) и последней пары чемпионов (`last_gap`) по поколениям |
| [solutions.json](results/solutions.json) | Итоговые стратегии каждой пары «метод, seed» |
| [settings.json](results/settings.json) | Параметры основной серии |
| [convergence.png](results/convergence.png) | Среднее и диапазон разрыва по поколениям |

## Проверка чувствительности

В [дополнительном эксперименте](REPORT.md#проверка-чувствительности-к-параметрам) сопоставляются две базовые и 17 изменённых конфигураций. Для каждой из них выполняются 30 запусков. При изменении размера популяции или числа соперников число поколений пересчитывается под общий бюджет. Остальные параметры берутся из `config.json`.

Запустите следующий код в Python из корня репозитория в том же окружении. Он печатает медианы в терминал. Все варианты настроек создаются в памяти.

```python
from statistics import median
import numpy as np
from experiment import ROOT, read_json
from run import simulate

base = read_json(ROOT / "config.json")


def compare(method, **changes):
    cfg = dict(base, **changes)
    scores = []
    for seed in range(base["first_seed"], base["first_seed"] + base["runs"]):
        result, _, _ = simulate(method, np.random.default_rng(seed), cfg)
        assert result["evaluations"] == 23040
        scores.append(result["score"])
    print(method, changes, round(median(scores), 4))


compare("current")
compare("archive")
for size, count in [(16, 6), (64, 6), (32, 4), (32, 8)]:
    compare("current", population=size, opponents=count,
            generations=23040 // (2 * size * count))
for key, values in {"tournament": [2, 5], "crossover": [0.5, 1.0],
                    "mutation": [0.1, 0.4], "sigma": [0.08, 0.32]}.items():
    for value in values:
        compare("current", **{key: value})
for slots in [1, 2, 5]:
    compare("archive", archive_slots=slots)
for depth in [6, 24]:
    compare("archive", archive_capacity=depth)
```

## На защите

В [сценарии на шесть минут](DEMO.md) показано, как обосновать параметры и разобрать результат партии. Для демонстрации сохранённой пары выполните `python demo.py --seed 2615 --match-seed 26`.
