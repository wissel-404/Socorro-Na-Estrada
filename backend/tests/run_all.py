"""Corre todos os testes e mostra um resumo.

Dentro de backend/, com a .venv activa:
    python tests/run_all.py
    python tests/run_all.py tests/platform     (só uma pasta ou um ficheiro)
"""

import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
LINE = "=" * 64


class Results:
    """Guarda o resultado de cada teste enquanto o pytest corre."""

    def __init__(self) -> None:
        self.outcomes: dict[str, str] = {}

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        # Um teste tem três fases (setup, call, teardown); basta uma falhar.
        if report.failed:
            self.outcomes[report.nodeid] = "failed"
        elif report.skipped:
            self.outcomes.setdefault(report.nodeid, "skipped")
        elif report.when == "call":
            self.outcomes.setdefault(report.nodeid, "passed")

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed:  # nem deu para ler o ficheiro
            self.outcomes[report.nodeid] = "failed"


def format_time(seconds: float) -> str:
    minutes, rest = divmod(seconds, 60)
    return f"{int(minutes)} min {rest:.1f} s"


def print_summary(outcomes: dict[str, str], seconds: float) -> None:
    by_file: dict[str, Counter] = defaultdict(Counter)
    for test, outcome in outcomes.items():
        by_file[test.split("::")[0]][outcome] += 1
    total = Counter(outcomes.values())

    print(f"\n{LINE}\nRESUMO DOS TESTES\n{LINE}")
    print(f"{'Ficheiro':<42}{'Passaram':>10}{'Falharam':>11}")
    for file, count in sorted(by_file.items()):
        print(f"{file:<42}{count['passed']:>10}{count['failed']:>11}")

    failed = [test for test, outcome in outcomes.items() if outcome == "failed"]
    if failed:
        print("\nTestes que falharam:")
        for test in failed:
            print(f"  - {test}")

    print(f"\nTotal:     {len(outcomes)}")
    print(f"Passaram:  {total['passed']}")
    print(f"Falharam:  {total['failed']}")
    if total["skipped"]:
        print(f"Ignorados: {total['skipped']}")
    print(f"Tempo:     {format_time(seconds)}\n{LINE}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    # Os caminhos contam a partir de onde se escreveu o comando, não de backend/.
    arguments = [
        str(Path(item).resolve()) if Path(item).exists() else item
        for item in sys.argv[1:]
    ]
    os.chdir(BACKEND)
    results = Results()
    start = time.perf_counter()
    code = pytest.main(
        [
            "-q",
            "--tb=short",
            "--disable-warnings",
            "--continue-on-collection-errors",  # um ficheiro partido não trava os outros
            *arguments,
        ],
        plugins=[results],
    )
    print_summary(results.outcomes, time.perf_counter() - start)
    return int(code)


if __name__ == "__main__":
    sys.exit(main())
