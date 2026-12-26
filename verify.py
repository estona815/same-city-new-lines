"""Verify Hamamatsu's bridge, including the two optional browser downloads.
Python 3.9+ standard library. Reads local files only.
"""
import argparse
import copy
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://www.e-stat.go.jp/municipalities/cities/absorption-separation-of-municipalities/"
TOWNS = {"三方原町", "大原町", "根洗町", "初生町", "三幸町", "豊岡町", "東三方町"}
EXPECTED = [
    ([608000, 155927, 25551], [-355, -81, -57], [35141, -35577, -57]),
    ([280167, 63282, 11893], [-59, 17, -17], [15260, -15302, -17]),
]
UNITS = ["residents", "households"]
SCENARIOS = ["town_split", "hypothetical_shortcut"]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def extract():
    html = (HERE / "index.html").read_text(encoding="utf-8")
    return json.loads(html.split('<script id="source-data" type="application/json">', 1)[1]
                      .split("</script>", 1)[0])


def reconstruct(d):
    result, flows = {}, {}
    old, new, towns = d["old"], d["current"], d["towns"]
    require([r[0] for r in old + new] == [str(n) for n in range(22131, 22141)], "code order")
    require(len(towns) == 7 and {t[0] for t in towns} == TOWNS, "seven distinct towns")
    require(d["city"] == [[789478, 355342], [788985, 355283]], "published totals")
    require(all(type(v) is int and v >= 0 for r in old + new for v in r[3:]), "ward count")
    require(all(type(v) is int and v >= 0 for t in towns for v in t[1:]), "town count")
    for u, unit in enumerate(UNITS):
        dec = {r[0]: r[u+3] for r in old}
        jan = [r[u+3] for r in new]
        moved_boundary = sum(t[u+1] for t in towns)
        require(moved_boundary == (35496, 15319)[u], "December district subtotal")
        require(sum(t[u+3] for t in towns) == (35492, 15315)[u], "January district subtotal")
        require(sum(dec.values()) == d["city"][0][u], "December ward coverage")
        require(sum(jan) == d["city"][1][u], "January ward coverage")
        # Independently recover Hamana as the residual, without reading the UI's edges.
        four = sum(dec[str(k)] for k in range(22131, 22135))
        chuo = four + moved_boundary
        tenryu = dec["22137"]
        net = d["city"][0][u] - tenryu
        correct = [chuo, net-chuo, tenryu]
        shortcut = [four, net-four, tenryu]
        require(correct == EXPECTED[u][0], "recast baseline")
        for k, before in enumerate([correct, shortcut]):
            delta = [x-y for x, y in zip(jan, before)]
            require(delta == EXPECTED[u][k+1], "ward deltas")
            require(sum(delta) == d["city"][1][u]-d["city"][0][u], "city change")
            for i, ward in enumerate(new):
                result[SCENARIOS[k], unit, ward[0]] = (ward[1], before[i], jan[i], delta[i])
        for code, count in dec.items():
            if code != "22135":
                target = {"22136": "22139", "22137": "22140"}.get(code, "22138")
                flows.setdefault((code, target, "Full ward"), {})[unit] = count
        flows.setdefault(("22135", "22138", "Mikatahara"), {})[unit] = moved_boundary
        flows.setdefault(("22135", "22139", "Remainder"), {})[unit] = dec["22135"] - moved_boundary
    return result, flows


def check_csv(d, rows, expected):
    actual = {}
    for r in rows:
        key = r["scenario"], r["unit"], r["ward_2024"]
        require(key not in actual, "duplicate comparison")
        require([r["dec_source"], r["jan_source"], r["boundary"]] ==
                [d["sources"][k] for k in ["old", "cur", "guide"]], "CSV sources")
        actual[key] = (r["name"], int(r["dec_2023_recast"]), int(r["jan_2024"]), int(r["change"]))
    require(actual == expected, "comparison rows")


def check_bridge(d, parts, expected):
    actual, ids = {}, set()
    for item in parts:
        require(item["@id"] not in ids, "duplicate flow id")
        ids.add(item["@id"])
        require(item["from"].startswith(BASE) and item["to"].startswith(BASE), "e-Stat identifiers")
        key = item["from"][len(BASE):], item["to"][len(BASE):], item["part"]
        require(key not in actual, "duplicate flow")
        require(d["sources"]["old"]+"#page=1" in item["sources"], "ward source")
        require(d["sources"]["guide"] in item["sources"], "boundary rule")
        actual[key] = {k: item[k] for k in UNITS}
        if item["part"] == "Mikatahara":
            rows = sorted((r["schema:name"], r["residents"], r["households"]) for r in item["town"])
            require(rows == sorted(tuple(r[:3]) for r in d["towns"]), "district source rows")
    require(actual == expected, "source-to-target mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--bridge", type=Path)
    args = parser.parse_args()
    data = extract()
    rows, flows = reconstruct(data)
    print("Reconstructed two months, two units and three new wards.")
    for unit in UNITS:
        print(unit, "Chuo changes", [rows[k, unit, "22138"][-1] for k in SCENARIOS])
    for case in ("omit", "duplicate", "shift"):
        bad = copy.deepcopy(data)
        if case == "omit":
            bad["towns"].pop()
        elif case == "duplicate":
            bad["towns"][0][0] = bad["towns"][1][0]
        else:
            bad["towns"][0][1] += 1
        try:
            reconstruct(bad)
        except ValueError:
            continue
        raise RuntimeError("Missed " + case)
    print("Omitted, duplicate-name and off-by-one town controls rejected.")
    if args.csv:
        with args.csv.open(encoding="utf-8-sig", newline="") as f:
            check_csv(data, csv.DictReader(f), rows)
        print("CSV verified against reconstructed values.")
    if args.bridge:
        items = json.loads(args.bridge.read_text(encoding="utf-8"))["schema:hasPart"]
        check_bridge(data, items, flows)
        wrong = copy.deepcopy(items)
        next(i for i in wrong if i["part"] == "Mikatahara")["to"] = BASE+"22139"
        try:
            check_bridge(data, wrong, flows)
        except ValueError as err:
            require(str(err) == "source-to-target mismatch", "unexpected negative control")
            print("JSON-LD verified. Wrong ward with unchanged city total rejected.")
        else:
            raise RuntimeError("Missed balanced misallocation")


if __name__ == "__main__":
    main()
