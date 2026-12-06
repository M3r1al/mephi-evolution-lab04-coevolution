"""Два хода из сохранённой пары стратегий и независимый разбор её уязвимости."""
import argparse
import numpy as np
from experiment import ROOT, read_json
from game import COLORS, Game, decode

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=("current","archive"), default="current")
    parser.add_argument("--seed", type=int, default=2615, help="seed обучения в results")
    parser.add_argument("--match-seed", type=int, default=26)
    arg = parser.parse_args()
    saved = [s for s in read_json(ROOT/"results/solutions.json")
             if (s["method"], s["seed"]) == (arg.method, arg.seed)]
    if not saved:
        parser.error("В results/solutions.json нет такой пары method и seed")
    c = read_json(ROOT/"config.json")
    game = Game(c)
    a, d = (np.array(saved[0][key]) for key in ("attacker","defender"))
    (pa,), (qa,) = decode(a[None,:])
    (pd,), (qd,) = decode(d[None,:])
    rng = np.random.default_rng(arg.match_seed)
    i, j = rng.choice(3,p=pa), rng.choice(3,p=pd)
    k, l = rng.choice(3,p=qa[i,j]), rng.choice(3,p=qd[j,i])
    print("Вероятности дебюта по цветам", ", ".join(COLORS))
    print("Первый игрок:", np.round(pa,3), "Второй игрок:", np.round(pd,3))
    for turn, (x, y, score) in enumerate([(i,j,game.one[i,j]),(k,l,game.two[k,l])],1):
        print(f"Ход {turn}. {COLORS[x]} / {COLORS[y]}. Очки первого игрока {score:+.0f}")
    print(f"Итог партии {game.one[i,j]+game.two[k,l]:+.0f}")
    high, low = game.best_responses(a, d)
    value = game.matches(a[None,:],d[None,:])[0,0]
    print(f"Ожидание {value:.3f}. Интервал лучших ответов [{low:.3f}, {high:.3f}]. "
          f"Разрыв {high-low:.3f}.")
