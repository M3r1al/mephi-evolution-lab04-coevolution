"""Дерево двухходовой игры и точные лучшие ответы."""
import numpy as np

COLORS = ("синий", "зелёный", "красный")
OTHER = np.array([[j for j in range(3) if j != i] for i in range(3)])


def payoff(weights):
    # Строка — цвет первого игрока, столбец — цвет второго.
    return np.asarray(weights)[:, None] * (1 - 2*np.eye(3))


def decode(genomes):
    first = genomes[:, :3].copy()
    total = first.sum(axis=1, keepdims=True)
    first = np.divide(first, total, out=np.full_like(first, 1/3), where=total > 0)
    fraction = genomes[:, 3:].reshape(-1, 3, 3)
    follow = np.zeros((len(first), 3, 3, 3))
    for own in range(3):
        follow[:, own, :, OTHER[own, 0]] = fraction[:, own]
        follow[:, own, :, OTHER[own, 1]] = 1 - fraction[:, own]
    return first, follow


class Game:
    def __init__(self, c):
        self.one, self.two = payoff(c["round1"]), payoff(c["round2"])

    def matches(self, attacker, defender):
        a, pa = decode(attacker)
        b, pb = decode(defender)
        # Переменные i,j — дебют, k,l — продолжение. Складываем оба раунда.
        a_terms = a[:, :, None, None] * ((pa @ self.two) + self.one[None, :, :, None])
        b_terms = b[:, None, :, None] * pb.transpose(0, 2, 1, 3)
        return a_terms.reshape(len(a), -1) @ b_terms.reshape(len(b), -1).T

    def best_responses(self, attacker, defender):
        (a,), (pa,) = decode(attacker[None, :])
        (b,), (pb,) = decode(defender[None, :])
        maximum, minimum = np.zeros(3), np.zeros(3)
        for i in range(3):
            for j in range(3):
                gain = self.two @ pb[j, i]
                loss = pa[i, j] @ self.two
                maximum[i] += b[j] * (self.one[i, j] + gain[OTHER[i]].max())
                minimum[j] += a[i] * (self.one[i, j] + loss[OTHER[j]].min())
        return float(maximum.max()), float(minimum.min())


class StrategyAverage:
    """Реализационно эквивалентная смесь чемпионов с одинаковыми весами."""
    def __init__(self):
        self.opening_mass = np.zeros(3)
        self.follow_mass = np.zeros((3, 3))

    def include(self, genome):
        (first,), _ = decode(genome[None, :])
        self.opening_mass += first
        self.follow_mass += first[:, None]*genome[3:].reshape(3, 3)
        conditional = np.divide(self.follow_mass, self.opening_mass[:, None],
                                out=np.full((3, 3), .5),
                                where=self.opening_mass[:, None] > 0)
        return np.r_[self.opening_mass/self.opening_mass.sum(), conditional.ravel()]
