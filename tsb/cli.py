"""Score clients from a JSON file and print a short submission-ready note per client.

Usage: python3 -m tsb.cli examples/sample_clients.json
"""
import json
import sys

from tsb.client import Client, YearRecord, score
from tsb.verticals import VERTICALS


def note(res):
    lines = [f"## {res['client']} ({VERTICALS[res['vertical']][2]}, {res['employees']} employees, {res['size_class']})",
             f"- {res['recordables']} recordable cases over {res['hours']:,.0f} hours. "
             f"TRIR {res['trir']} (exact 95% range {res['trir_95ci'][0]} to {res['trir_95ci'][1]}), DART {res['dart']}."]
    for p in res["peers"]:
        if p["peer_trir"] is None:
            lines.append(f"- vs {p['peer']}: BLS does not publish this benchmark.")
            continue
        lines.append(
            f"- vs {p['peer']} (TRIR {p['peer_trir']}, mean of {p['years_published']} published years): "
            f"expected {p['expected_cases']} cases, saw {p['actual_cases']}. "
            f"An exactly average peer shows this few {p['p_this_few_if_average']:.0%} of the time "
            f"and this many {p['p_this_many_if_average']:.0%} of the time. Verdict: {p['verdict']}. "
            f"Zero-claim years needed to prove 'safer than peers' at 95%: {p['clean_years_needed']}.")
    return "\n".join(lines)


def main(path):
    data = json.loads(open(path).read())
    for c in data["clients"]:
        cl = Client(c["name"], c["vertical"], c["employees"], c.get("state", "US"),
                    [YearRecord(**y) for y in c["years"]])
        print(note(score(cl)))
        print()


if __name__ == "__main__":
    main(sys.argv[1])
