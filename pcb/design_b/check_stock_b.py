"""Variant B, stage 4: live JLCPCB stock/price check of the BOM (pcb/fab_b/grindzero_b_bom_jlc.csv).

Queries the public JLCPCB parts search (the one the parts library page uses) for every LCSC number and writes
checks/stage4_stock_<date>.txt: model, package, library type (basic / extended / preferred extended), stock,
unit price at the ordered quantity, cost. Exit code 1 if a part is missing, out of stock for the order or its
package does not match the footprint family.
Usage: ../../.venv/bin/python check_stock_b.py [boards]   (default 5)
"""
import csv
import datetime
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BOM = os.path.join(HERE, "..", "fab_b", "grindzero_b_bom_jlc.csv")
URL = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
PKG = {"C_0402": "0402", "R_0402": "0402", "C_0603": "0603", "SOT-23-5": "SOT-23-5", "SOT-23": "SOT-23",
       "SOD-123": "SOD-123", "ESOP-8": "ESOP-8", "SOP-16": "SOP-16"}


def query(code):
    req = urllib.request.Request(URL, data=json.dumps({"keyword": code, "currentPage": 1, "pageSize": 5}).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    for c in d["data"]["componentPageInfo"]["list"] or []:
        if c["componentCode"] == code:
            return c
    return None


def main():
    boards = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out, bad, total, ext, pref = [], 0, 0.0, 0, 0
    out.append(f"{'LCSC':9s} {'qty':>4s} {'model':24s} {'package':10s} {'library':9s} {'stock':>9s} {'unit':>7s} {'cost':>6s}  BOM")
    for r in csv.DictReader(open(BOM)):
        code, refs = r["LCSC Part #"], r["Designator"].split(",")
        qty = len(refs) * boards
        c = query(code)
        if c is None:
            out.append(f"{code:9s} {qty:4d} NOT FOUND")
            bad += 1
            continue
        lib = c["componentLibraryType"]
        lib = "basic" if lib == "base" else ("pref-ext" if c.get("preferredComponentFlag") else "extended")
        if lib == "extended":
            ext += 1
        elif lib == "pref-ext":
            pref += 1
        price = [p["productPrice"] for p in c["componentPrices"]
                 if p["startNumber"] <= qty and (p["endNumber"] == -1 or qty <= p["endNumber"])]
        unit = price[0] if price else c["componentPrices"][0]["productPrice"]
        least = c.get("leastNumber") or 1
        cost = unit * max(qty, least)
        total += cost
        fam = next((v for k, v in PKG.items() if r["Footprint"].startswith(k)), None)
        pkg = c.get("componentSpecificationEn") or ""
        ok = c["stockCount"] >= qty and (fam is None or fam.replace("-", "").lower() in pkg.replace("-", "").lower())
        bad += not ok
        out.append(f"{code:9s} {qty:4d} {c['componentModelEn'][:24]:24s} {pkg[:10]:10s} {lib:9s} {c['stockCount']:9d} "
                   f"{unit:7.4f} {cost:6.2f}  {r['Comment']} {'OK' if ok else 'CHECK'}")
    out += ["", f"boards {boards}; unique parts {len(out) - 1}; extended {ext} (x 3 USD feeder fee in Economic PCBA), "
            f"preferred extended {pref} (no feeder fee [JLC rule, ASSUMED unchanged])",
            f"component cost {total:.2f} USD (unit prices at the order quantity, before attrition/minimum buy extras)",
            "PASS" if not bad else f"{bad} CHECK"]
    path = os.path.join(HERE, "checks", f"stage4_stock_{datetime.date.today().isoformat()}.txt")
    open(path, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
