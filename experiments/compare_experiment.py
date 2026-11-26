import argparse
import csv
from pathlib import Path
from random import Random
from statistics import mean

from src.hash_table import HashTable
from src.probing_table import ProbingTable

OUTPUT = Path(__file__).resolve().parent
CAPACITY = 4093
TRIALS = 12
QUERIES = 2000
SEED = 2026


def sample_urls(rng, count):
    identifiers = rng.sample(range(1 << 40), count)
    return [f"https://example.org/item/{identifier:010x}" for identifier in identifiers]


def measure(chaining_only=False):
    targets = [level / 4 for level in range(1, 17)] if chaining_only else [level / 10 for level in range(1, 10)]
    sample_capacity = max(CAPACITY, int(CAPACITY * targets[-1]))
    rng = Random(SEED)
    types = (HashTable,) if chaining_only else (HashTable, ProbingTable)
    names = ("chain",) if chaining_only else ("chain", "probe")
    raw = [[[] for _ in targets] for _ in types]
    for _ in range(TRIALS):
        urls = sample_urls(rng, sample_capacity + QUERIES)
        misses = urls[sample_capacity:]
        tables = [table_type(CAPACITY, max_load=None) for table_type in types]
        count = 0
        for level, target in enumerate(targets):
            limit = int(CAPACITY * target)
            for index in range(count, limit):
                for table in tables:
                    table.put(urls[index], index)
            count = limit
            hits = rng.choices(urls[:count], k=QUERIES)
            for dataset, table in zip(raw, tables):
                dataset[level].append((
                    mean(table.find(key)[1] for key in hits),
                    mean(table.find(key)[1] for key in misses),
                ))
    for level, target in enumerate(targets):
        load = int(CAPACITY * target) / CAPACITY
        for name, dataset in zip(names, raw):
            hit, miss = zip(*dataset[level])
            if name == "chain":
                expected_hit = 1 + load / 2
                expected_miss = load
            else:
                expected_hit = (1 + 1 / (1 - load)) / 2
                expected_miss = (1 + 1 / (1 - load)**2) / 2
            yield (target, load, name, mean(hit), mean(miss), expected_hit, expected_miss)


def graph(rows, path):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), layout="constrained")
    fig.suptitle("Hash table search cost by load factor", fontsize=16, weight="bold")
    for axis, name, observed, theory in zip(axes, ("Successful search", "Unsuccessful search"),
                                           (3, 4), (5, 6)):
        for method, label, color in (("chain", "Chaining", "#00776b"), ("probe", "Linear probing", "#a83c27")):
            data = [row for row in rows if row[2] == method]
            if not data:
                continue
            x = [row[0] for row in data]
            axis.plot(x, [row[theory] for row in data], "--", color=color, alpha=.7, label=f"{label} theory")
            axis.plot(x, [row[observed] for row in data], "o-", color=color, markersize=4, label=f"{label} measured")
        axis.set(title=name, xlabel="Target load factor α", ylabel="Mean nodes or slots examined", ylim=(0, None))
        axis.xaxis.set_major_locator(MultipleLocator(.1))
        axis.grid(alpha=.22)
        axis.legend(frameon=False, fontsize=8)
    fig.savefig(path, dpi=180)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chain-only", action="store_true")
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    rows = list(measure(args.chain_only))
    basename = "chaining" if args.chain_only else "results"
    with (OUTPUT / f"{basename}.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(("target_load", "actual_load", "method", "hit_mean", "miss_mean", "hit_theory", "miss_theory"))
        writer.writerows(rows)
    if args.chain_only:
        from .probe_experiment import write_chaining_svg

        write_chaining_svg(rows, OUTPUT / "chaining.svg")
    elif args.plot:
        graph(rows, OUTPUT / f"{basename}.png")
    for target, _, name, hit, miss, _, _ in rows:
        print(f"α={target:.1f}  {name:<5}  성공 {hit:6.3f}  실패 {miss:6.3f}")


if __name__ == "__main__":
    main()
