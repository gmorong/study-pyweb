"""Generate reproducible results from the latency CSV."""
import csv
import hashlib
import shutil
import statistics
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

data = Path("data/latency.csv")
digest = hashlib.sha256(data.read_bytes()).hexdigest()
cache_key = hashlib.sha256(Path(__file__).read_bytes() + digest.encode()).hexdigest()
cache = Path(".cache") / cache_key
output = Path("docs/generated")
output.mkdir(parents=True, exist_ok=True)
table = cache / "table.md"
graph = cache / "latency.svg"

if table.exists() and graph.exists():
    print("Кэш результатов: попадание")
else:
    print("Кэш результатов: пересчёт")
    groups = defaultdict(list)
    with data.open(newline="") as source:
        for row in csv.DictReader(source):
            groups[int(row["workers"])].append(float(row["latency_ms"]))
    means = [(workers, statistics.mean(values)) for workers, values in sorted(groups.items())]
    maximum = max(value for _, value in means)
    width = max(360, 80 + 110 * len(means))
    bars = []
    for index, (workers, value) in enumerate(means):
        x = 50 + 110 * index
        height = 150 * value / maximum
        y = 185 - height
        bars.append(f'<rect x="{x}" y="{y}" width="62" height="{height}" fill="#4051b5"/>')
        bars.append(f'<text x="{x+31}" y="{y-6}">{value:.1f}</text>')
        bars.append(f'<text x="{x+31}" y="208">{escape(str(workers))}</text>')
    cache.mkdir(parents=True, exist_ok=True)
    graph.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 234" role="img">'
        '<title>Средняя задержка в мс по числу воркеров</title>'
        '<rect width="100%" height="100%" fill="white"/>'
        '<g text-anchor="middle" font-family="sans-serif" font-size="14">'
        + "".join(bars) + '</g></svg>',
        encoding="utf-8",
    )
    rows = ["| Воркеры | Наблюдения | Среднее, мс |", "| ---: | ---: | ---: |"]
    rows += [f"| {workers} | {len(groups[workers])} | {value:.2f} |" for workers, value in means]
    table.write_text("\n".join(rows), encoding="utf-8")

shutil.copyfile(graph, output / graph.name)
commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
built = datetime.now(timezone.utc).isoformat(timespec="seconds")
(output / "results.md").write_text(
    "# Результаты эксперимента\n\n"
    "![Средняя задержка по числу воркеров](latency.svg)\n\n"
    + table.read_text(encoding="utf-8")
    + f"\n\n- Коммит сборки: `{commit}`\n- Дата сборки: `{built}`\n"
    + f"- Версия данных, SHA-256: `{digest}`\n",
    encoding="utf-8",
)
