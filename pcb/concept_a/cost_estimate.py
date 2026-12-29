"""GRIND ZERO - stage 1 cost estimate (rev. C10): 5 PCBs, 3 or 5 assembled, shipped to Germany.

Prices: JLCPCB/LCSC live data and jlcpcb.com fee pages, retrieved 2026-12-01.
Low/high range instead of a single number (review C3: fixtures, DDP duty, THT legs, MOQ).
The binding number is the JLCPCB quote with the real BOM/CPL in stage 4.
"""
USD_PER_EUR = 1.0907       # ECB reference rate 2026-12-01
VAT = 0.19
GSD_LIMIT_USD = 150        # Global Standard Direct line: <= 150 USD (quote dialog)
SHIP_GSD, SHIP_DDP = 6.17, 23.21

parts = {   # USD qty 1+, LCSC number in the key
    "ESP32-S3-MINI-1-N8 (C2913206)": 4.7248,
    "BQ24073RGTR (C15220)": 2.2238,
    "MAX17048G+T10 (C2682616)": 1.9497,
    "TLV75733PDBVR (C485517)": 0.199,
    "DW01A (C351410)": 0.0376,
    "FS8205A (C908265)": 0.0719,
    "3x AO3401A (C15127)": 3 * 0.0823,
    "4x AO3400A (C20917)": 4 * 0.078,
    "HX711 (C6705483)": 0.5072,
    "S8550 (C105432)": 0.017,
    "BAV70 auto-on OR (C68978, Basic)": 0.0153,
    "USBLC6-2SC6 (C2827654)": 0.045,
    "SMF12A VBUS TVS (C178259)": 0.0229,
    "2x TS-1187A (C318884)": 2 * 0.0197,
    "LTST-S270KRKT side LED (C125114)": 0.0345,
    "USB-C 16P (C2765186)": 0.0726,
}
USB_C_MOQ = 0.0             # live API: minPurchaseNum 1 (review round 6)
PASSIVES_PER_BOARD = 0.60
PASSIVES_MOQ_EXTRA = 1.50
UNIQUE_PARTS = 31          # 16 parts + 15 passive values (rev. C10 BOM)
XRAY_PARTS_PER_BOARD = 3   # module, BQ24073 QFN, MAX17048 DFN
JOINTS = 270


def xray_cost(n_components, high):
    """Fee page: 1-10 pcs 1.64 USD, 11-50 pcs 0.82 USD. All-units (low) vs incremental (high) is not stated."""
    if n_components <= 10:
        return n_components * 1.64
    return (10 * 1.64 + (n_components - 10) * 0.82) if high else n_components * 0.82


def order(n, high):
    c = {}
    c["PCB 5 pcs 2L 1.0 mm LF-HASL, 70x70 with break-off frame"] = 5.20
    c["Parts"] = n * (sum(parts.values()) + PASSIVES_PER_BOARD) + PASSIVES_MOQ_EXTRA + USB_C_MOQ
    c["Setup (Standard, single side)"] = 25.56
    c["Stencil"] = 8.21
    c[f"Feeder loading {UNIQUE_PARTS} x 1.53"] = UNIQUE_PARTS * 1.53
    k = n * XRAY_PARTS_PER_BOARD
    c[f"X-ray {k} components"] = xray_cost(k, high)
    c["SMT joints"] = max(n * JOINTS * 0.0016, n * 0.48)
    c["Packing"] = 0.50
    c["Fixtures (2, listed for 1-29 pcs)"] = 16.42
    if high:
        c["USB shell legs hand-soldered (3.58 + 4 legs x 0.0164)"] = 3.58 + n * 4 * 0.0164
        c["Frame/panel fee (unknown, allowance)"] = 5.00
    return c


def total(c):
    goods = sum(c.values())
    if goods <= GSD_LIMIT_USD:
        ship, how = SHIP_GSD, "Global Standard Direct"
    else:
        ship, how = SHIP_DDP, "DHL Express DDP"
    duty_usd = 3 * USD_PER_EUR if goods / USD_PER_EUR <= 150 else 0.0
    vat = (goods + ship + duty_usd) * VAT          # VAT base includes the duty
    goods_eur = goods / USD_PER_EUR
    extra_eur = 2                              # Union handling fee per declaration (since 2026-11-01)
    if goods_eur <= 150:
        extra_eur += 3                         # temporary duty per HS line (<= EUR 150); above: standard tariff, PCBA assumed 0 %
    duty_eur = 3 if goods_eur <= 150 else 0
    extra_eur += max(15, 0.02 * (duty_eur + vat / USD_PER_EUR))   # DHL disbursement: 2 % of advanced duties + VAT, min 15 EUR
    usd = goods + ship + vat + extra_eur * USD_PER_EUR
    return goods, ship, how, vat, usd


if __name__ == "__main__":
    print("parts per board (USD):", round(sum(parts.values()) + PASSIVES_PER_BOARD, 2))
    for n in (3, 5):
        for high in (False, True):
            c = order(n, high)
            goods, ship, how, vat, usd = total(c)
            print(f"\n=== {n} assembled, {'HIGH' if high else 'LOW'} estimate ===")
            for k, v in c.items():
                print(f"  {k:62s} {v:8.2f} USD")
            print(f"  {'Subtotal JLCPCB':62s} {goods:8.2f} USD")
            print(f"  {'Shipping ' + how:62s} {ship:8.2f} USD")
            print(f"  {'VAT 19 %':62s} {vat:8.2f} USD")
            ge = goods / USD_PER_EUR
            ex = 2 + (3 if ge <= 150 else 0) + max(15, 0.02 * ((3 if ge <= 150 else 0) + vat / USD_PER_EUR))
            print(f"  {'EU handling 2 EUR (+3 EUR duty <= 150 EUR) + DHL disbursement (2 %, min 15 EUR)':62s} {ex * USD_PER_EUR:8.2f} USD")
            print(f"  {'TOTAL':62s} {usd:8.2f} USD = {usd / USD_PER_EUR:7.2f} EUR  ({usd / USD_PER_EUR / n:6.2f} EUR per assembled board)")
