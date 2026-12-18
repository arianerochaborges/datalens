import pandas as pd

from .audit import numbers
from .imports import check


def evaluate(
    df: pd.DataFrame, rules: list[dict], names: dict[str, str | None]
) -> list[dict]:
    """Rule identifiers always refer to original headers, even after name reuse."""
    findings = []
    cache = {}
    for rule in rules:
        sources = [rule["column"], *rule.get("additional", [])]
        check(all(source in names for source in sources), "column")
        active = all(names[source] is not None for source in sources)
        labels = [names[source] or source for source in sources]
        finding = dict(rule=rule, active=active, labels=labels, ids=[], checked=0)
        findings.append(finding)
        if not active:
            continue
        for key in labels:
            if key not in cache:
                cache[key] = df[key].str.strip()
        if len(labels) > 1:
            keys = pd.concat([cache[key] for key in labels], axis=1)
            complete = keys[keys.ne("").all(axis=1)]
            bad = complete.duplicated(keep=False)
        else:
            s = cache[labels[0]]
            s = s[s != ""]
            if rule["kind"] == "range":
                bad = ~numbers(s).between(rule["low"], rule["high"])
            elif rule["kind"] == "allowed":
                bad = ~s.isin(rule["allowed"])
            else:
                bad = s.duplicated(keep=False)
        finding.update(ids=bad.index[bad].tolist(), checked=len(bad))
    return findings
