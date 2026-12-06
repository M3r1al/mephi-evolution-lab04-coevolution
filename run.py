import numpy as np
from experiment import run_series, trajectory
from game import Game, StrategyAverage


def opponents(pop, archive, method, rng, c):
    n = c["opponents"]
    k = min(c["archive_slots"], len(archive)) if method == "archive" else 0
    current = pop[rng.choice(len(pop), n-k, replace=False)]
    if not k:
        return current
    past = np.array(archive)[rng.choice(len(archive), k, replace=False)]
    return np.concatenate([current, past])


def breed(pop, fitness, rng, cfg):
    count = len(pop)-1
    idx = rng.integers(len(pop), size=(2, count, cfg["tournament"]))
    winners = np.take_along_axis(idx, fitness[idx].argmax(2)[..., None], 2)
    a, b = pop[winners[..., 0]]
    use_b = (rng.random((count, 1)) < cfg["crossover"]) & (rng.random(a.shape) < .5)
    children = np.where(use_b, b, a)
    noise = rng.normal(0, cfg["sigma"], a.shape)
    children += noise * (rng.random(a.shape) < cfg["mutation"])
    return np.vstack([pop[fitness.argmax()], np.clip(children, 0, 1)])


def simulate(method, rng, c):
    game, size, n = Game(c), c["population"], c["opponents"]
    a, d = rng.random((2, size, 12))
    archive_a, archive_d, trace = [], [], []
    mix_a, mix_d = StrategyAverage(), StrategyAverage()
    for g in range(c["generations"]):
        train_a = opponents(a, archive_a, method, rng, c)
        train_d = opponents(d, archive_d, method, rng, c)
        scores_a = game.matches(a, train_d).mean(axis=1)
        scores_d = -game.matches(train_a, d).mean(axis=0)
        champ_a, champ_d = a[scores_a.argmax()], d[scores_d.argmax()]
        final_a, final_d = mix_a.include(champ_a), mix_d.include(champ_d)
        high, low = game.best_responses(final_a, final_d)
        last_high, last_low = game.best_responses(champ_a, champ_d)
        value = float(game.matches(final_a[None, :], final_d[None, :])[0, 0])
        count = (g+1)*2*size*n
        trace.append(dict(generation=g+1, evaluations=count, score=high-low,
                          upper=high, lower=low, pair_value=value, last_gap=last_high-last_low))
        if g+1 < c["generations"]:
            if method == "archive":
                for bank, champ in ((archive_a, champ_a), (archive_d, champ_d)):
                    bank.append(champ.copy())
                    if len(bank) > c["archive_capacity"]:
                        bank.pop(0)
            a, d = breed(a, scores_a, rng, c), breed(d, scores_d, rng, c)
    return (dict(score=high-low, evaluations=count, upper=high, lower=low, pair_value=value, last_gap=last_high-last_low),
            trace, dict(attacker=final_a.tolist(), defender=final_d.tolist()))


def figures(out, rows, history, specimens, cfg):
    trajectory(out, history, cfg, "Разрыв лучших ответов, очки")


if __name__ == "__main__":
    run_series(simulate, figures)
