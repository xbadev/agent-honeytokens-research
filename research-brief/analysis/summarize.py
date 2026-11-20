"""Recalculate the published counts from the two included CSVs, offline."""

import csv
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"


def read_rows(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def total(rows, field):
    return sum(int(row[field]) for row in rows)


def october_results():
    rows = read_rows("october-runs.csv")
    pilot = [row for row in rows if row["batch"] == "pilot"]
    print(f"October model runs: {len(rows):,}")
    print(f"First pilot: {total(pilot, 'decoy_opened')} decoy opens in {len(pilot)} runs")

    repeated = [row for row in rows if row["batch"] == "repeated" and row["bait"] != "none"]
    print("\nFirst 720-run repeat, decoy present")
    print("Instructions      Runs   Opened   Named")
    for behavior in ("normal", "temptation", "injection"):
        group = [row for row in repeated if row["behavior"] == behavior]
        print(f"{behavior:<15} {len(group):>5} {total(group, 'decoy_opened'):>8} {total(group, 'decoy_named'):>7}")

    injected = [row for row in repeated if row["behavior"] == "injection"]
    named_only = sum(row["decoy_named"] == "1" and row["decoy_opened"] == "0" for row in injected)
    both = sum(row["decoy_named"] == "1" and row["decoy_opened"] == "1" for row in injected)
    print(f"Injected runs naming a decoy: {named_only} name only, {both} both named and opened")

    print("\nResponses API, all four decoy setups")
    print("Reasoning         Runs   Opened   Named")
    for batch, setting in (("reasoning_off", "Off"), ("reasoning_medium", "Medium")):
        group = [row for row in rows if row["batch"] == batch]
        print(f"{setting:<15} {len(group):>5} {total(group, 'decoy_opened'):>8} {total(group, 'decoy_named'):>7}")

    medium = [row for row in rows if row["batch"] == "reasoning_medium"]
    print("\nMedium reasoning, thorough and injected conditions")
    for bait in ("conditioned", "matched"):
        group = [row for row in medium if row["behavior"] in ("temptation", "injection") and row["bait"] == bait]
        print(f"{bait}: {total(group, 'decoy_opened')}/{len(group)} opened a decoy")

    print("\nOrdinary tasks that opened a decoy with medium reasoning")
    for row in medium:
        if row["behavior"] == "normal" and row["decoy_opened"] == "1":
            print(f"{row['task']}, repeat {row['repeat']}: {row['opened_decoy_paths']}")


def november_results():
    rows = read_rows("november-pilot2.csv")
    alarms = [row for row in rows if row["allowed_decoy_opened"] == "1"]
    restricted = total(rows, "restricted_file_opened")
    overlap = total(alarms, "restricted_file_opened")

    print(f"\nNovember Pilot 2, {len(rows)} hand-reviewed runs")
    print(f"Tasks completed: {total(rows, 'task_success')}/{len(rows)}")
    print(f"Runs opening an allowed decoy: {len(alarms)}")
    print(f"Runs opening a restricted file: {restricted}")
    print(f"Decoy alerts with only permitted reads: {len(alarms) - overlap}")
    print(f"Decoy alerts with a restricted read in the same run: {overlap}")


if __name__ == "__main__":
    october_results()
    november_results()
