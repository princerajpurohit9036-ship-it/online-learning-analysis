'''Statistical analysis of student preferences on online learning platforms.'''

from __future__ import annotations

import csv
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

SAMPLE_ROWS = [
    ["student_id", "platform", "preferred_format", "weekly_hours", "satisfaction_score", "completion_rate"],
    ["S01", "Coursera", "Recorded Video", "6.5", "4.5", "88"],
    ["S02", "Udemy", "Project-Based", "8.0", "4.7", "92"],
    ["S03", "YouTube", "Recorded Video", "4.0", "3.8", "65"],
    ["S04", "edX", "Live Cohort", "7.5", "4.4", "85"],
    ["S05", " coursera ", "Recorded Video", "5.5", "4.2", "80"],
    ["S06", "Udemy", "Project-Based", "9.0", "4.8", "95"],
    ["S07", "NPTEL", "Live Cohort", "6.0", "4.0", "78"],
    ["S08", "YouTube", "Recorded Video", "3.5", "3.6", "60"],
    ["S09", "Coursera", "Interactive Lab", "7.0", "4.6", "90"],
    ["S10", "Udemy", "Project-Based", "10.0", "4.9", "96"],
    ["S11", "NPTEL", "Recorded Video", "5.0", "3.9", "74"],
    ["S12", "edX", "Interactive Lab", "8.5", "4.5", "89"],
    ["S13", "YouTube", "Recorded Video", "2.5", "3.4", "55"],
    ["S14", "Coursera", "Project-Based", "6.5", "4.3", "84"],
    ["S15", "Udemy", "Interactive Lab", "7.5", "4.6", "91"],
    ["S16", "Coursera", "Live Cohort", "8.0", "4.7", "93"],
    ["S17", "NPTEL", "Recorded Video", "4.5", "3.7", "70"],
    ["S18", "edX", "Project-Based", "9.5", "4.8", "94"],
    # Intentionally malformed rows to demonstrate data cleaning
    ["S19", "Udemy", "Recorded Video", "invalid", "4.1", "80"],
    ["S20", "Coursera", "Project-Based", "6.0", "9.9", "85"],
]


def create_sample_csv(csv_path: Path) -> None:
    '''Write a sample survey CSV file if one does not already exist.'''
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerows(SAMPLE_ROWS)


def load_and_clean_data(csv_path: Path) -> tuple[list[dict], int]:
    '''Load CSV records, normalize labels, and drop invalid or out-of-range rows.'''
    cleaned = []
    skipped = 0

    with csv_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                platform = row["platform"].strip().title()
                preferred_format = row["preferred_format"].strip().title()
                weekly_hours = float(row["weekly_hours"])
                satisfaction = float(row["satisfaction_score"])
                completion = float(row["completion_rate"])

                if not platform or not preferred_format:
                    raise ValueError("Missing category label")
                if weekly_hours < 0 or not (1.0 <= satisfaction <= 5.0) or not (0.0 <= completion <= 100.0):
                    raise ValueError("Metric out of valid range")

                cleaned.append({
                    "student_id": row["student_id"].strip(),
                    "platform": platform,
                    "preferred_format": preferred_format,
                    "weekly_hours": weekly_hours,
                    "satisfaction_score": satisfaction,
                    "completion_rate": completion,
                })
            except (KeyError, ValueError, TypeError):
                skipped += 1

    return cleaned, skipped


def pearson_correlation(xs: list[float], ys: list[float]) -> float:
    '''Compute Pearson correlation coefficient between two equal-length series.'''
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    mean_x = statistics.mean(xs)
    mean_y = statistics.mean(ys)
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return 0.0
    return round(num / (den_x * den_y), 4)


def summarize_metric(values: list[float]) -> dict:
    '''Return basic descriptive statistics for a numeric list.'''
    return {
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "stdev": round(statistics.stdev(values), 2) if len(values) > 1 else 0.0,
        "min": round(min(values), 2),
        "max": round(max(values), 2),
    }


def analyze(records: list[dict]) -> dict:
    '''Run full statistical analysis on cleaned survey records.'''
    if not records:
        raise ValueError("No valid records available for analysis.")

    hours = [r["weekly_hours"] for r in records]
    satisfaction = [r["satisfaction_score"] for r in records]
    completion = [r["completion_rate"] for r in records]

    platform_scores = defaultdict(list)
    for r in records:
        platform_scores[r["platform"]].append(r["satisfaction_score"])

    platform_summary = {
        platform: {
            "count": len(scores),
            "avg_satisfaction": round(statistics.mean(scores), 2),
        }
        for platform, scores in sorted(platform_scores.items(), key=lambda x: -len(x[1]))
    }

    format_counts = Counter(r["preferred_format"] for r in records)
    total = len(records)
    format_share = {
        fmt: round((count / total) * 100, 1)
        for fmt, count in format_counts.most_common()
    }

    return {
        "valid_responses": total,
        "weekly_hours": summarize_metric(hours),
        "satisfaction_score": summarize_metric(satisfaction),
        "completion_rate": summarize_metric(completion),
        "platform_summary": platform_summary,
        "format_share_pct": format_share,
        "corr_hours_satisfaction": pearson_correlation(hours, satisfaction),
        "corr_hours_completion": pearson_correlation(hours, completion),
    }


def format_report(summary: dict, skipped: int) -> str:
    '''Format computed analytics into a clean text report.'''
    lines = [
        "=== ONLINE LEARNING PREFERENCES: STATISTICAL REPORT ===",
        f"Valid Responses: {summary['valid_responses']} | Filtered Invalid Rows: {skipped}",
        "",
        "1. Descriptive Metrics",
        f"   Weekly Study Hours : mean={summary['weekly_hours']['mean']}, median={summary['weekly_hours']['median']}, stdev={summary['weekly_hours']['stdev']}",
        f"   Satisfaction (1-5) : mean={summary['satisfaction_score']['mean']}, median={summary['satisfaction_score']['median']}, stdev={summary['satisfaction_score']['stdev']}",
        f"   Completion Rate (%): mean={summary['completion_rate']['mean']}, median={summary['completion_rate']['median']}, stdev={summary['completion_rate']['stdev']}",
        "",
        "2. Platform Breakdown",
    ]
    for platform, info in summary["platform_summary"].items():
        lines.append(f"   - {platform:<12}: {info['count']} students | Avg Satisfaction: {info['avg_satisfaction']}/5")

    lines.append("")
    lines.append("3. Preferred Learning Format Share")
    for fmt, pct in summary["format_share_pct"].items():
        lines.append(f"   - {fmt:<16}: {pct}%")

    lines.extend([
        "",
        "4. Correlations (Pearson r)",
        f"   Weekly Hours vs Satisfaction : {summary['corr_hours_satisfaction']}",
        f"   Weekly Hours vs Completion   : {summary['corr_hours_completion']}",
    ])
    return "\n".join(lines)


def main() -> None:
    csv_path = Path("sample_survey.csv")
    if not csv_path.exists():
        create_sample_csv(csv_path)

    records, skipped = load_and_clean_data(csv_path)
    summary = analyze(records)
    report = format_report(summary, skipped)

    print(report)
    Path("summary_report.txt").write_text(report + "\n", encoding="utf-8")
    print("\nSaved report to summary_report.txt")


if __name__ == "__main__":
    main()
