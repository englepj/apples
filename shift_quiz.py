"""Shift Happens — supply & demand shift scenarios with live phone voting.

Runs as a game inside streamlit_app.py (sidebar: "Shift Happens", or ?game=shifts).
Also runs on its own:  streamlit run shift_quiz.py

How it works
------------
* The instructor opens the presenter view (?present=1). It creates a 4-letter
  room and shows a QR code + link on the projector.
* Students scan the QR code. Their phone shows the current scenario and big
  A/B/C/D buttons. They can change their vote until voting closes.
* Votes are anonymous: each phone gets a random token in its URL, nothing else.
* Rooms live in server memory (st.cache_resource), shared by every session on
  the same Streamlit process. They reset if the app restarts or sleeps.

Inside streamlit_app.py the presenter screen uses the app's instructor unlock;
students never need it. Optional secret, if the QR code shows the wrong address:
  app_url = "https://yourapp.streamlit.app"
"""

from __future__ import annotations

import io
import random
import threading
import time
import uuid

import altair as alt
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

try:
    import segno  # QR codes, pure Python
except ImportError:  # app still works, just without the QR image
    segno = None

from shift_scenarios import (DECKS, DEFAULT_DECK, KIND_LABELS, MARKETS, SCENARIO_BY_ID,
                             SCENARIOS)

LETTERS = "ABCDE"
ROOM_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ"  # no I or O
ROOM_TTL_SECONDS = 12 * 3600
STUDENT_REFRESH = 2  # seconds
PRESENTER_REFRESH = 1.5

DEMAND_COLOR = "#2563eb"
SUPPLY_COLOR = "#c2410c"
OLD_COLOR = "#9ca3af"
CORRECT_COLOR = "#16a34a"
OTHER_COLOR = "#94a3b8"
CONTROL_COLOR = "#7c3aed"
DWL_COLOR = "#6b7280"


# --------------------------------------------------------------------------
# Shared room store (one per server process)
# --------------------------------------------------------------------------
@st.cache_resource
def _store() -> dict:
    return {"rooms": {}, "lock": threading.Lock()}


def _prune(rooms: dict) -> None:
    cutoff = time.time() - ROOM_TTL_SECONDS
    for code in [c for c, r in rooms.items() if r["touched"] < cutoff]:
        del rooms[code]


def create_room(order: list[str]) -> str:
    store = _store()
    with store["lock"]:
        _prune(store["rooms"])
        while True:
            code = "".join(random.choices(ROOM_ALPHABET, k=4))
            if code not in store["rooms"]:
                break
        store["rooms"][code] = {
            "order": order,
            "pos": 0,
            "phase": "open",  # open -> closed -> revealed
            "votes": {},  # scenario id -> {token: option index}
            "touched": time.time(),
        }
    return code


def get_room(code: str | None) -> dict | None:
    if not code:
        return None
    return _store()["rooms"].get(code.strip().upper())


def update_room(code: str, **changes) -> None:
    store = _store()
    with store["lock"]:
        room = store["rooms"].get(code)
        if room:
            room.update(changes)
            room["touched"] = time.time()


def go_to(code: str, pos: int) -> None:
    room = get_room(code)
    if room:
        pos = max(0, min(pos, len(room["order"]) - 1))
        update_room(code, pos=pos, phase="open")


def cast_vote(code: str, scenario_id: str, token: str, choice: int) -> bool:
    store = _store()
    with store["lock"]:
        room = store["rooms"].get(code)
        if not room or room["phase"] != "open":
            return False
        if room["order"][room["pos"]] != scenario_id:
            return False  # presenter already moved on
        room["votes"].setdefault(scenario_id, {})[token] = choice
        room["touched"] = time.time()
    return True


def reset_votes(code: str, scenario_id: str) -> None:
    store = _store()
    with store["lock"]:
        room = store["rooms"].get(code)
        if room:
            room["votes"].pop(scenario_id, None)
            room["phase"] = "open"
            room["touched"] = time.time()


def tally(room: dict, scenario: dict) -> list[int]:
    counts = [0] * len(scenario["options"])
    for choice in room["votes"].get(scenario["id"], {}).values():
        if 0 <= choice < len(counts):
            counts[choice] += 1
    return counts


def results_table(room: dict) -> pd.DataFrame:
    """Aggregate counts only — no per-student data."""
    rows = []
    for i, sid in enumerate(room["order"], start=1):
        sc = SCENARIO_BY_ID[sid]
        counts = tally(room, sc)
        n = sum(counts)
        row = {
            "question": i,
            "market": sc["market"],
            "type": KIND_LABELS[sc["kind"]],
            "correct": LETTERS[sc["answer"]],
            "votes": n,
            "pct_correct": round(100 * counts[sc["answer"]] / n) if n else None,
        }
        for j, c in enumerate(counts):
            row[f"votes_{LETTERS[j]}"] = c
        rows.append(row)
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Graph
# --------------------------------------------------------------------------
def _equilibrium(a: float, b: float) -> tuple[float, float]:
    """Demand P = 12 + a - Q, Supply P = 2 - b + Q (a, b = horizontal shifts)."""
    q = (10 + a + b) / 2
    return q, 12 + a - q


@st.cache_data(show_spinner=False)
def shift_graph_png(d: float, s: float, graph: str | None = None) -> bytes:
    fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=130)
    qs = [0.0, 15.0]

    def demand(a):
        return [12 + a - q for q in qs]

    def supply(b):
        return [2 - b + q for q in qs]

    def mark(q, p, label, color):
        ax.plot([q, q], [0, p], ls=":", color=color, lw=1)
        ax.plot([0, q], [p, p], ls=":", color=color, lw=1)
        ax.plot(q, p, "o", color=color, ms=7, zorder=5)
        ax.annotate(label, (q, p), textcoords="offset points", xytext=(8, 6),
                    fontsize=11, color=color, weight="bold")

    q1, p1 = _equilibrium(0, 0)

    if graph in ("move", "move_down"):
        ax.plot(qs, demand(0), color=DEMAND_COLOR, lw=2.5)
        ax.text(11.15, 1.1, "D", color=DEMAND_COLOR, fontsize=13, weight="bold")
        p_a, p_b = (7, 9.5) if graph == "move" else (7, 4.5)
        qa, qb = 12 - p_a, 12 - p_b
        mark(qa, p_a, "A", OLD_COLOR)
        mark(qb, p_b, "B", DEMAND_COLOR)
        ax.annotate("", xy=(qb, p_b), xytext=(qa, p_a),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=2,
                                    shrinkA=8, shrinkB=8))
        ax.set_title("Movement along the demand curve (no shift)", fontsize=12)
    else:
        changed_d, changed_s = d != 0, s != 0
        ax.plot(qs, demand(0), color=OLD_COLOR if changed_d else DEMAND_COLOR, lw=2.2,
                ls="--" if changed_d else "-")
        ax.plot(qs, supply(0), color=OLD_COLOR if changed_s else SUPPLY_COLOR, lw=2.2,
                ls="--" if changed_s else "-")
        def dlabel(a, text, color):  # where demand crosses P = 1
            ax.text(11 + a + 0.15, 1.1, text, color=color, fontsize=12, weight="bold")

        def slabel(b, text, color):  # where supply crosses P = 13
            ax.text(11 + b + 0.25, 12.7, text, color=color, fontsize=12, weight="bold")

        dlabel(0, "D₁" if changed_d else "D", OLD_COLOR if changed_d else DEMAND_COLOR)
        slabel(0, "S₁" if changed_s else "S", OLD_COLOR if changed_s else SUPPLY_COLOR)
        if changed_d:
            ax.plot(qs, demand(d), color=DEMAND_COLOR, lw=2.6)
            dlabel(d, "D₂", DEMAND_COLOR)
            y = 3.2
            ax.annotate("", xy=(12 - y + d, y), xytext=(12 - y, y),
                        arrowprops=dict(arrowstyle="-|>", color=DEMAND_COLOR, lw=2))
        if changed_s:
            ax.plot(qs, supply(s), color=SUPPLY_COLOR, lw=2.6)
            slabel(s, "S₂", SUPPLY_COLOR)
            y = 11
            ax.annotate("", xy=(y - 2 + s, y), xytext=(y - 2, y),
                        arrowprops=dict(arrowstyle="-|>", color=SUPPLY_COLOR, lw=2))
        mark(q1, p1, "E₁", OLD_COLOR if (changed_d or changed_s) else "black")
        if changed_d or changed_s:
            q2, p2 = _equilibrium(d, s)
            mark(q2, p2, "E₂", "black")

    ax.set_xlim(0, 15)
    ax.set_ylim(0, 14)
    ax.set_xlabel("Quantity", fontsize=11)
    ax.set_ylabel("Price", fontsize=11)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()


# --------------------------------------------------------------------------
# Numeric market: surplus, price controls, taxes, subsidies, externalities
# --------------------------------------------------------------------------
def _shoelace(poly: list[tuple[float, float]]) -> tuple[float, tuple[float, float]]:
    """Area and centroid of a polygon (repeated points are fine)."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if abs(a) < 1e-12:
        return 0.0, (0.0, 0.0)
    return abs(a) / 2, (cx / (3 * a), cy / (3 * a))


def market_outcome(control: tuple | None, mkey: str = "peaches") -> dict:
    """CS, PS, government money and deadweight loss in MARKETS[mkey] under an optional policy:
      ("ceiling" | "floor", price)
      ("tax" | "subsidy", amount, "sellers" | "buyers")   per-crate wedge
      ("externality", e)        e > 0 benefit / e < 0 cost to outsiders per crate
      ("externality_fix", e)    the same, plus the per-crate tax/subsidy that corrects it
    Assumes the crates that do trade go to the highest-value buyers and come from
    the lowest-cost sellers."""
    a, b, c, d = (MARKETS[mkey][k] for k in "abcd")
    qe = (a - c) / (b + d)
    pe = a - b * qe
    kind = control[0] if control else None
    pc = control[1] if kind in ("ceiling", "floor") else None
    binding = (kind == "ceiling" and pc < pe) or (kind == "floor" and pc > pe)
    e = control[1] if kind in ("externality", "externality_fix") else 0
    side = control[2] if kind in ("tax", "subsidy") and len(control) > 2 else "sellers"
    # wedge w = buyer price - seller price (+ for a tax, - for a subsidy)
    if kind in ("tax", "subsidy"):
        w = control[1] if kind == "tax" else -control[1]
    elif kind == "externality_fix":
        w = -e  # tax an external cost, subsidize an external benefit
    else:
        w = 0
    if binding:
        qt = min((a - pc) / b, (pc - c) / d)
        pbuy = psell = pc
    else:
        qt = (a - c - w) / (b + d)
        pbuy = a - b * qt
        psell = pbuy - w
    value, cost = a - b * qt, c + d * qt  # last buyer's value, last seller's cost
    gov = w * qt  # + revenue, - spending
    lo, hi = sorted((pbuy, psell))
    polys = {
        "cs": [(0, pbuy), (0, a), (qt, value), (qt, pbuy)],
        "ps": [(0, c), (0, psell), (qt, psell), (qt, cost)],
        "gov": [(0, lo), (0, hi), (qt, hi), (qt, lo)] if abs(gov) > 1e-9 else [],
    }
    # social curves: marginal social benefit / cost
    msb = lambda q: a + max(e, 0) - b * q  # noqa: E731
    msc = lambda q: c + max(-e, 0) + d * q  # noqa: E731
    qstar = (a - c + e) / (b + d)
    if e:
        polys["dwl"] = ([(qt, msb(qt)), (qstar, msb(qstar)), (qt, msc(qt))]
                        if abs(qt - qstar) > 1e-9 else [])
    else:
        polys["dwl"] = [(qt, value), (qe, pe), (qt, cost)] if abs(qt - qe) > 1e-9 else []
    areas = {k: _shoelace(v)[0] if v else 0.0 for k, v in polys.items()}
    return dict(qe=qe, pe=pe, qt=qt, pp=pbuy, pbuy=pbuy, psell=psell, binding=binding,
                kind=kind, pc=pc, w=w, side=side, e=e, qstar=qstar,
                msb=msb, msc=msc,
                qd=(a - pbuy) / b, qs=(psell - c) / d, polys=polys,
                cs=areas["cs"], ps=areas["ps"], gov=gov, dwl=areas["dwl"],
                ts=areas["cs"] + areas["ps"] + gov)


def _money(v: float, sign: bool = False) -> str:
    v = round(v, 2)
    body = f"${abs(v):,.0f}" if v == int(v) else f"${abs(v):,.2f}"
    if sign:
        return "no change" if v == 0 else ("+" if v > 0 else "−") + body
    return ("−" if v < 0 else "") + body


def _policy_name(control) -> str:
    kind = control[0]
    if kind in ("tax", "subsidy"):
        return f"With the ${control[1]:g} {kind}"
    if kind == "externality_fix":
        return f"With the ${abs(control[1]):g} {'tax' if control[1] < 0 else 'subsidy'}"
    return "With the control"


def surplus_table_md(control, mkey: str = "peaches") -> str:
    kind = control[0]
    unit = MARKETS[mkey].get("unit_word", "Crates").capitalize()
    if kind in ("externality", "externality_fix"):
        free = market_outcome(("externality", control[1]), mkey)
        cols = [("Free market", free)]
        if kind == "externality_fix":
            cols.append((_policy_name(control), market_outcome(control, mkey)))
        out = ["| | " + " | ".join(n for n, _ in cols) + " |",
               "|---|" + "---:|" * len(cols)]
        out.append(f"| {unit} sold | " + " | ".join(f"{m['qt']:g}" for _, m in cols) + " |")
        out.append("| Best for society | " + " | ".join(f"{m['qstar']:g}" for _, m in cols) + " |")
        if kind == "externality_fix":
            out.append("| Tax revenue (+) or subsidy cost (−) | "
                       + " | ".join(_money(m["gov"]) for _, m in cols) + " |")
        out.append("| Deadweight loss | " + " | ".join(_money(m["dwl"]) for _, m in cols) + " |")
        return "\n".join(out)
    before, after = market_outcome(None, mkey), market_outcome(control, mkey)
    rows = [("Consumer surplus", "cs"), ("Producer surplus", "ps")]
    if kind == "tax":
        rows.append(("Tax revenue", "gov"))
    elif kind == "subsidy":
        rows.append(("Subsidy cost to taxpayers", "gov"))
    rows += [("Total surplus", "ts"), ("Deadweight loss", "dwl")]
    first = "No policy" if kind in ("tax", "subsidy") else "Free market"
    out = [f"| | {first} | {_policy_name(control)} | Change |", "|---|---:|---:|---:|"]
    for label, k in rows:
        out.append(f"| {label} | {_money(before[k])} | {_money(after[k])} | "
                   f"{_money(after[k] - before[k], sign=True)} |")
    return "\n".join(out)


GOV_COLOR = "#16a34a"
MSB_COLOR = "#0d9488"
MSC_COLOR = "#b91c1c"


@st.cache_data(show_spinner=False)
def numeric_graph_png(control: tuple | None, shade: str, revealed: bool,
                      labels: str = "points", hide_policy: bool = False,
                      mkey: str = "peaches") -> bytes:
    M = MARKETS[mkey]
    a, b, c, d = (M[k] for k in "abcd")
    m = market_outcome(control, mkey)
    kind = m["kind"]
    show_policy = revealed or not hide_policy
    fig, ax = plt.subplots(figsize=(6.4, 5.0), dpi=130)
    qmax, pmax = 20, 24 if kind in ("externality", "externality_fix") else 20
    ax.plot([0, qmax], [a, a - b * qmax], color=DEMAND_COLOR, lw=2.6, zorder=3)
    ax.plot([0, qmax], [c, c + d * qmax], color=SUPPLY_COLOR, lw=2.6, zorder=3)
    ax.text(min((a - 1) / b, 19.0), 2.2, "D", color=DEMAND_COLOR, fontsize=14, weight="bold")
    ax.text(18.9, c + d * 18.9 + 0.7, "S", color=SUPPLY_COLOR, fontsize=14, weight="bold")

    extra_intercepts = []  # (q, p, color) of policy / social curves
    if kind in ("ceiling", "floor"):
        pc = m["pc"]
        ax.axhline(pc, color=CONTROL_COLOR, ls="--", lw=2, zorder=4)
        tag = f"Price {kind} ${pc:g}"
        if revealed and not m["binding"]:
            tag += " (not binding)"
        ax.text(0.3, pc + 0.35, tag, color=CONTROL_COLOR, fontsize=11, weight="bold")
    elif kind in ("tax", "subsidy") and show_policy:
        w, word = m["w"], kind
        if m["side"] == "sellers":  # supply moves by the wedge
            c2 = c + w
            ax.plot([0, qmax], [c2, c2 + d * qmax], color=SUPPLY_COLOR, lw=2.2, ls="--", zorder=3)
            name = "S + tax" if w > 0 else "S − subsidy"
            xl = 16.0 if w > 0 else 17.6
            ax.text(xl, c2 + d * xl + 0.8, name, color=SUPPLY_COLOR,
                    fontsize=12, weight="bold", ha="center")
            extra_intercepts.append((0, c2, SUPPLY_COLOR) if c2 >= 0 else (-c2 / d, 0, SUPPLY_COLOR))
        else:  # demand moves by the wedge
            a2 = a - w
            ax.plot([0, qmax], [a2, a2 - b * qmax], color=DEMAND_COLOR, lw=2.2, ls="--", zorder=3)
            name = "D − tax" if w > 0 else f"D + {word}"
            ax.text(a2 - 2.6, 2.2, name, color=DEMAND_COLOR, fontsize=12, weight="bold",
                    ha="right")
            extra_intercepts.append((0, a2, DEMAND_COLOR))
    elif kind in ("externality", "externality_fix"):
        e = m["e"]
        if e > 0:
            ax.plot([0, qmax], [a + e, a + e - b * qmax], color=MSB_COLOR, lw=2.4, ls="--", zorder=3)
            name = "MSB" + (" = D + subsidy" if kind == "externality_fix" and revealed else "")
            ax.text(16.3, a + e - b * 16.3 + 0.8, name, color=MSB_COLOR, fontsize=12, weight="bold")
            extra_intercepts.append((0, a + e, MSB_COLOR))
        else:
            ax.plot([0, qmax], [c - e, c - e + d * qmax], color=MSC_COLOR, lw=2.4, ls="--", zorder=3)
            name = "MSC" + (" = S + tax" if kind == "externality_fix" and revealed else "")
            ax.text(13.0, c - e + d * 13.0 + 1.1, name, color=MSC_COLOR, fontsize=12, weight="bold")
            extra_intercepts.append((0, c - e, MSC_COLOR))

    if revealed:
        fills = {"cs": (DEMAND_COLOR, "CS"), "ps": (SUPPLY_COLOR, "PS"),
                 "gov": (GOV_COLOR, "Tax revenue" if m["gov"] > 0 else "Subsidy cost"),
                 "dwl": (DWL_COLOR, "DWL")}
        show = {"cs": ["cs"], "ps": ["ps"], "ts": ["cs", "ps"],
                "all": ["cs", "ps", "gov", "dwl"], "eq": []}[shade]
        if kind in ("externality", "externality_fix"):
            show = ["dwl"] if shade != "eq" else []  # the lesson is the lost triangle
        for k in show:
            poly = m["polys"][k]
            if not poly:
                continue
            color, name = fills[k]
            area, (cx, cy) = _shoelace(poly)
            xs, ys = [x for x, _ in poly], [y for _, y in poly]
            if k == "gov" and m["gov"] < 0:  # subsidy overlaps CS and PS: outline only
                ax.fill(xs, ys, facecolor="none", edgecolor=color, hatch="\\\\\\", lw=1.6, zorder=2)
            else:
                ax.fill(xs, ys, color=color, alpha=0.42 if k == "dwl" else 0.22, zorder=1,
                        hatch="///" if k == "dwl" else None,
                        edgecolor=color if k == "dwl" else None)
            label = f"{name} = {_money(abs(area) if k != 'gov' else abs(m['gov']))}"
            if k == "gov" and m["gov"] < 0:
                ax.annotate(label, (m["qt"] - 1, (m["pbuy"] + m["psell"]) / 2),
                            xytext=(m["qt"] + 0.6, 3.2), fontsize=11, weight="bold", color=GOV_COLOR,
                            arrowprops=dict(arrowstyle="-", color=GOV_COLOR, lw=1))
            elif k == "gov":
                ax.text(cx, cy, label, ha="center", va="center", fontsize=11, weight="bold",
                        color="#14532d", zorder=6)
            elif k == "ps" and kind == "subsidy":  # keep clear of the hatched cost box
                ax.text(0.3, 4.4, label, ha="left", va="center", fontsize=11.5,
                        weight="bold", color="#1f2937", zorder=6)
            elif area < 15:  # small triangle: label beside it with a pointer
                if kind == "floor":
                    dx, dy = (2.8, -2.8) if area < 6 else (4.5, -4.2)
                elif kind in ("subsidy",) or (kind == "externality" and m["e"] > 0):
                    dx, dy = 2.2, 3.2
                elif kind == "externality":
                    dx, dy = 3.2, -3.4
                else:
                    dx, dy = 3.5, 3.0
                ax.annotate(label, (cx, cy), xytext=(cx + dx, cy + dy),
                            fontsize=11, weight="bold", color="#374151",
                            arrowprops=dict(arrowstyle="-", color="#374151", lw=1))
            else:
                ax.text(cx, cy, label, ha="center", va="center", fontsize=11.5,
                        weight="bold", color="#1f2937", zorder=6)
        if kind == "externality_fix":
            ax.text(m["qstar"] + 0.5, 1.0, "No DWL", fontsize=11, weight="bold", color="#374151")
        # shortage / surplus at the control price
        if kind in ("ceiling", "floor") and m["binding"]:
            qs, qd, pc = m["qs"], m["qd"], m["pc"]
            lo, hi = sorted((qs, qd))
            y = pc - 1.5 if kind == "ceiling" else pc + 0.9
            ax.annotate("", xy=(hi, y), xytext=(lo, y),
                        arrowprops=dict(arrowstyle="<->", color=CONTROL_COLOR, lw=1.8))
            word = "Shortage" if kind == "ceiling" else "Surplus"
            ax.text((lo + hi) / 2, y + (-0.75 if kind == "ceiling" else 0.35),
                    f"{word} = {hi - lo:g}", ha="center", color=CONTROL_COLOR,
                    fontsize=11, weight="bold")
            ax.plot([m["qt"]] * 2, [0, pc], ls=":", color=CONTROL_COLOR, lw=1.2)

    # Labeled points: intercepts always; equilibrium and the triangle corners when
    # labels == "points" (or once the answer is revealed).
    def point(q, p, color, offset):
        ax.plot(q, p, "o", color=color, ms=6.5, zorder=8, clip_on=False)
        text = f"${p:g}" if q == 0 else f"({q:g}, ${p:g})"
        ax.annotate(text, (q, p), xytext=offset, textcoords="offset points",
                    fontsize=11, weight="bold", color=color, zorder=9,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))

    point(0, a, DEMAND_COLOR, (8, -4))
    point(0, c, SUPPLY_COLOR, (8, -4))
    for q, p, color in extra_intercepts:
        point(q, p, color, (8, -4) if q == 0 else (6, 6))
    if labels == "points" or revealed:
        mkt_color = OLD_COLOR if (kind in ("tax", "subsidy", "externality_fix") and show_policy) else "black"
        ax.plot([m["qe"]] * 2, [0, m["pe"]], ls=":", color=mkt_color, lw=1)
        ax.plot([0, m["qe"]], [m["pe"]] * 2, ls=":", color=mkt_color, lw=1)
        crowded = kind == "ceiling" and m["binding"] and m["pe"] - m["pc"] < 1.5
        point(m["qe"], m["pe"], mkt_color, (10, 8) if crowded else (12, -4))
        if kind in ("ceiling", "floor") and m["binding"]:
            pc, qt = m["pc"], m["qt"]
            if kind == "ceiling":
                point(m["qs"], pc, SUPPLY_COLOR, (-58, 6))
                point(m["qd"], pc, DEMAND_COLOR, (8, 4))
                point(qt, a - b * qt, DEMAND_COLOR, (8, 4))
            else:
                point(m["qd"], pc, DEMAND_COLOR, (-62, 6) if m["qd"] >= 8 else (8, 6))
                point(m["qs"], pc, SUPPLY_COLOR, (6, -16))
                point(qt, c + d * qt, SUPPLY_COLOR, (-60, -14))
        elif (kind in ("tax", "subsidy") and show_policy) or kind == "externality_fix":
            qt, pb, ps_ = m["qt"], m["pbuy"], m["psell"]
            ax.plot([qt] * 2, [0, max(pb, ps_)], ls=":", color="black", lw=1)
            up, down = (8, 4), (8, -16)
            point(qt, pb, DEMAND_COLOR, up if pb > ps_ else (-62, -16))
            point(qt, ps_, SUPPLY_COLOR, down if pb > ps_ else (-62, 4))
        elif kind == "externality" and revealed:
            qs_ = m["qstar"]
            col = MSB_COLOR if m["e"] > 0 else MSC_COLOR
            p_star = m["msc"](qs_)
            ax.plot([qs_] * 2, [0, p_star], ls=":", color=col, lw=1.2)
            point(qs_, p_star, col, (8, 6) if m["e"] > 0 else (-70, 6))

    ax.set_xlim(0, qmax)
    ax.set_ylim(0, pmax)
    ax.set_xticks(range(0, qmax + 1, 2))
    ax.set_yticks(range(0, pmax + 1, 2))
    ax.set_yticklabels([f"${v}" for v in range(0, pmax + 1, 2)])
    ax.grid(True, color="#d1d5db", lw=0.6, zorder=0)
    ax.set_xlabel(f"Quantity ({M['q_unit']})", fontsize=11)
    ax.set_ylabel(f"Price ($ per {M.get('p_unit', 'crate')})", fontsize=11)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()


MR_COLOR = "#0d9488"
PROFIT_COLOR = "#16a34a"


@st.cache_data(show_spinner=False)
def monopoly_graph_png(a: float, b: float, mc: float, revealed: bool,
                       q_unit: str = "units", p_unit: str = "unit") -> bytes:
    """Single-price monopoly: demand P = a - bQ, MR = a - 2bQ, constant MC (= ATC).
    The question shows the curves with labeled intercepts; the reveal marks MR = MC,
    the price read off demand, the profit box and the deadweight loss."""
    qm = (a - mc) / (2 * b)
    pm = a - b * qm
    qc = (a - mc) / b
    qmax = int(-(-(a / b) // 2) * 2)  # room for demand's quantity intercept
    pmax = int(-(-(a + 2) // 2) * 2)
    fig, ax = plt.subplots(figsize=(6.4, 5.0), dpi=130)
    ax.plot([0, a / b], [a, 0], color=DEMAND_COLOR, lw=2.6, zorder=3)
    ax.plot([0, a / (2 * b)], [a, 0], color=MR_COLOR, lw=2.4, ls="--", zorder=3)
    ax.axhline(mc, color=SUPPLY_COLOR, lw=2.6, zorder=3)
    ax.text(min(a / b - 1.2, qmax - 1.5), b * 1.2 + 0.6, "D", color=DEMAND_COLOR, fontsize=14,
            weight="bold")
    ax.text(a / (2 * b) - 2.7, 1.0, "MR", color=MR_COLOR, fontsize=13,
            weight="bold")
    ax.text(qmax - 3.2, mc + 0.5, "MC = ATC", color=SUPPLY_COLOR, fontsize=12, weight="bold")

    def point(q, p, color, offset):
        ax.plot(q, p, "o", color=color, ms=6.5, zorder=8, clip_on=False)
        text = f"${p:g}" if q == 0 else f"({q:g}, ${p:g})"
        ax.annotate(text, (q, p), xytext=offset, textcoords="offset points",
                    fontsize=11, weight="bold", color=color, zorder=9,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))

    point(0, a, DEMAND_COLOR, (8, -4))
    point(0, mc, SUPPLY_COLOR, (8, 4))
    point(a / (2 * b), 0, MR_COLOR, (6, 6))
    point(a / b, 0, DEMAND_COLOR, (6, 6))
    if revealed:
        ax.fill([0, 0, qm, qm], [mc, pm, pm, mc], color=PROFIT_COLOR, alpha=0.22, zorder=1)
        ax.text(qm * 0.36, (mc + pm) / 2, f"Profit = {_money((pm - mc) * qm)}", ha="center",
                va="center", fontsize=11.5, weight="bold", color="#14532d", zorder=6)
        ax.fill([qm, qm, qc], [pm, mc, mc], color=DWL_COLOR, alpha=0.42, hatch="///",
                edgecolor=DWL_COLOR, zorder=1)
        dwl = 0.5 * (qc - qm) * (pm - mc)
        ax.annotate(f"DWL = {_money(dwl)}", (qm + (qc - qm) / 3, mc + (pm - mc) / 3),
                    xytext=(qm + (qc - qm) / 3 + 2.5, pm + 2.5), fontsize=11, weight="bold",
                    color="#374151", arrowprops=dict(arrowstyle="-", color="#374151", lw=1))
        ax.plot([qm, qm], [0, pm], ls=":", color="black", lw=1.2)
        ax.plot([0, qm], [pm, pm], ls=":", color="black", lw=1.2)
        point(qm, mc, MR_COLOR, (8, -16))
        point(qm, pm, DEMAND_COLOR, (8, 4))
        point(qc, mc, OLD_COLOR, (6, -16))
    ax.set_xlim(0, qmax)
    ax.set_ylim(0, pmax)
    ax.set_xticks(range(0, qmax + 1, 2))
    ax.set_yticks(range(0, pmax + 1, 2))
    ax.set_yticklabels([f"${v}" for v in range(0, pmax + 1, 2)])
    ax.grid(True, color="#d1d5db", lw=0.6, zorder=0)
    ax.set_xlabel(f"Quantity ({q_unit})", fontsize=11)
    ax.set_ylabel(f"Price ($ per {p_unit})", fontsize=11)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()


def has_exhibit(sc: dict) -> bool:
    """Questions whose graph or table goes up with the question, before the reveal."""
    return "num" in sc or "mono" in sc or "table" in sc


TABLE_KINDS = ("control", "tax", "subsidy", "externality")


def show_table(sc: dict) -> None:
    """Before/after table of who wins and loses (numeric policy questions only)."""
    control = sc.get("num", {}).get("control")
    if control and sc["kind"] in TABLE_KINDS:
        st.markdown(surplus_table_md(tuple(control), sc["num"].get("market", "peaches")))


def show_graph(sc: dict, revealed: bool = True, table: bool = True) -> None:
    if "table" in sc:  # a data table students read (costs, buyers)
        st.markdown(sc["table"])
    if "mono" in sc:
        m = sc["mono"]
        st.image(monopoly_graph_png(m["a"], m["b"], m["mc"], revealed, m.get("q_unit", "units"),
                                    m.get("p_unit", "unit")), width="stretch")
        return
    if sc.get("graph") in ("none", "table"):
        return
    if "num" in sc:
        control = sc["num"]["control"]
        st.image(numeric_graph_png(tuple(control) if control else None, sc["num"]["shade"],
                                   revealed, sc["num"].get("labels", "points"),
                                   sc["num"].get("pre") == "market",
                                   sc["num"].get("market", "peaches")),
                 width="stretch")
        if revealed and table:
            show_table(sc)
        return
    st.image(shift_graph_png(sc["d"], sc["s"], sc.get("graph")), width="stretch")
    if sc["kind"] == "double":
        st.caption("Drawn with one shift larger than the other. Make the other shift "
                   "bigger and the ambiguous variable goes the other way.")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _secret(name: str) -> str | None:
    try:
        return st.secrets.get(name) or st.secrets.get(name.upper())
    except Exception:  # no secrets file
        return None


def _base_url() -> str | None:
    url = _secret("app_url")
    if url:
        return url.rstrip("/")
    ctx_url = getattr(st.context, "url", None)
    if ctx_url:
        return ctx_url.split("?")[0].rstrip("/")
    return None


def _qr_png(text: str) -> bytes | None:
    if segno is None:
        return None
    buf = io.BytesIO()
    segno.make(text, error="m").save(buf, kind="png", scale=10, border=2)
    return buf.getvalue()


def _bars(sc: dict, counts: list[int], revealed: bool):
    df = pd.DataFrame({
        "option": [f"{LETTERS[i]}. {o}" for i, o in enumerate(sc["options"])],
        "votes": counts,
        "correct": [revealed and i == sc["answer"] for i in range(len(counts))],
    })
    return (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            y=alt.Y("option:N", sort=None, title=None,
                    axis=alt.Axis(labelFontSize=15, labelLimit=420)),
            x=alt.X("votes:Q", title=None, axis=alt.Axis(tickMinStep=1)),
            color=alt.condition("datum.correct", alt.value(CORRECT_COLOR),
                                alt.value(OTHER_COLOR)),
            tooltip=["option", "votes"],
        )
        .properties(height=46 * len(counts))
    )


# --------------------------------------------------------------------------
# Student (phone) view
# --------------------------------------------------------------------------
STUDENT_CSS = """
<style>
div[data-testid="stButton"] > button { min-height: 3.4rem; font-size: 1.1rem;
  text-align: left; justify-content: flex-start; }
.sh-market { font-size: 1.15rem; font-weight: 700; margin-bottom: .25rem; }
.sh-text { font-size: 1.1rem; line-height: 1.45; }
</style>
"""


def _student_token() -> str:
    token = st.query_params.get("v")
    if not token:
        token = uuid.uuid4().hex[:10]
        st.query_params["v"] = token  # survives a refresh, so no double votes
    return token


@st.fragment(run_every=STUDENT_REFRESH)
def _student_panel(code: str, token: str) -> None:
    room = get_room(code)
    if not room:
        st.error(f"Room **{code}** isn't open. Check the code on the screen.")
        return
    sid = room["order"][room["pos"]]
    sc = SCENARIO_BY_ID[sid]
    phase = room["phase"]
    mine = room["votes"].get(sid, {}).get(token)

    st.caption(f"Room {code} · Question {room['pos'] + 1} of {len(room['order'])} · "
               f"{KIND_LABELS[sc['kind']]}")
    st.markdown(f"<div class='sh-market'>Market: {sc['market']}</div>"
                f"<div class='sh-text'>{sc['text']}</div>", unsafe_allow_html=True)
    if has_exhibit(sc) and phase != "revealed":
        show_graph(sc, revealed=False)
    st.write("")

    if phase == "open":
        for i, opt in enumerate(sc["options"]):
            st.button(f"{LETTERS[i]}.  {opt}", key=f"vote_{sid}_{i}",
                      type="primary" if mine == i else "secondary",
                      width="stretch",
                      on_click=cast_vote, args=(code, sid, token, i))
        if mine is None:
            st.info("Tap your answer.")
        else:
            st.success(f"Vote recorded: **{LETTERS[mine]}**. Tap another to change it.")
        return

    # closed or revealed
    for i, opt in enumerate(sc["options"]):
        prefix = "✅ " if (phase == "revealed" and i == sc["answer"]) else ""
        you = "  ← your vote" if mine == i else ""
        st.markdown(f"{prefix}**{LETTERS[i]}.** {opt}{you}")
    st.write("")
    if phase == "closed":
        st.warning("Voting is closed. Eyes on the screen.")
    else:
        if mine is None:
            st.info(f"Answer: **{LETTERS[sc['answer']]}**. You didn't vote on this one.")
        elif mine == sc["answer"]:
            st.success(f"Correct — **{LETTERS[sc['answer']]}**.")
        else:
            st.error(f"Not quite. Answer: **{LETTERS[sc['answer']]}**.")
        st.write(sc["why"])
        if has_exhibit(sc):
            show_graph(sc)
        elif sc.get("graph") != "none":
            with st.expander("Show the graph"):
                show_graph(sc)


def student_view(code: str | None = None) -> None:
    st.markdown(STUDENT_CSS, unsafe_allow_html=True)
    st.subheader("Shift Happens")
    code = (code or "").strip().upper()
    if not code or not get_room(code):
        if code:
            st.error(f"No open room called **{code}**.")
        entered = st.text_input("Room code (on the screen)", max_chars=4).strip().upper()
        if st.button("Join", type="primary", width="stretch") and entered:
            st.query_params["room"] = entered
            st.rerun()
        return
    _student_panel(code, _student_token())


# --------------------------------------------------------------------------
# Presenter (projector) view
# --------------------------------------------------------------------------
PRESENTER_CSS = """
<style>
.sh-q-kind { font-size: 1rem; text-transform: uppercase; letter-spacing: .06em;
  opacity: .7; }
.sh-q-market { font-size: 1.6rem; font-weight: 700; margin: .2rem 0 .4rem; }
.sh-q-text { font-size: 2.1rem; line-height: 1.3; margin-bottom: .8rem; }
.sh-opt { font-size: 1.45rem; margin: .25rem 0; }
.sh-q-market.sh-compact { font-size: 1.3rem; }
.sh-q-text.sh-compact { font-size: 1.6rem; line-height: 1.28; margin-bottom: .5rem; }
.sh-opt.sh-compact { font-size: 1.25rem; margin: .2rem 0; }
.block-container { padding-top: 1.6rem; }
.sh-room { font-size: 2.4rem; font-weight: 800; letter-spacing: .08em; line-height: 1; }
.sh-count { font-size: 1.6rem; font-weight: 700; }
</style>
"""


def _passcode_ok() -> bool:
    passcode = _secret("instructor_passcode")
    if not passcode or st.session_state.get("sh_authed"):
        return True
    entered = st.text_input("Instructor passcode", type="password")
    if entered and entered == passcode:
        st.session_state["sh_authed"] = True
        st.rerun()
    elif entered:
        st.error("Wrong passcode.")
    return False


def _deck_settings() -> list[str] | None:
    """Returns a new question order if the instructor starts a new deck."""
    with st.expander("Deck settings", expanded=False):
        preset = st.radio("Deck", list(DECKS) + ["Everything"], horizontal=True)
        deck = DECKS.get(preset)
        if isinstance(deck, dict):  # a fixed list of scenario ids, in order
            pool = [SCENARIO_BY_ID[sid] for sid in deck["ids"]]
        else:
            kinds = st.multiselect(
                "Question types",
                options=list(KIND_LABELS),
                default=deck or list(KIND_LABELS),
                format_func=KIND_LABELS.get,
                key=f"sh_kinds_{preset}",
            )
            # topic decks keep to the peaches market; "Everything" shows all
            pool = [s for s in SCENARIOS if s["kind"] in kinds
                    and (deck is None or not s.get("review"))]
        chosen = st.multiselect(
            "Scenarios (in this order)",
            options=[s["id"] for s in pool],
            default=[s["id"] for s in pool],
            format_func=lambda sid: f"{SCENARIO_BY_ID[sid]['market']} — "
                                    f"{KIND_LABELS[SCENARIO_BY_ID[sid]['kind']]}",
            key=f"sh_chosen_{preset}_{len(pool)}_{pool[0]['id'] if pool else ''}",
        )
        shuffle = st.checkbox("Shuffle order", value=False)
        if st.button("Start new room with this deck", disabled=not chosen):
            order = list(chosen)
            if shuffle:
                random.shuffle(order)
            return order
    return None


@st.fragment(run_every=PRESENTER_REFRESH)
def _presenter_live(code: str, show_live_bars: bool) -> None:
    room = get_room(code)
    if not room:
        return
    sc = SCENARIO_BY_ID[room["order"][room["pos"]]]
    counts = tally(room, sc)
    n = sum(counts)
    phase = room["phase"]
    status = {"open": "🟢 Voting open", "closed": "⏸ Voting closed",
              "revealed": "✅ Answer revealed"}[phase]
    st.markdown(f"<span class='sh-count'>{n} vote{'s' if n != 1 else ''}</span>"
                f"&nbsp;&nbsp;{status}", unsafe_allow_html=True)
    if phase == "revealed" or show_live_bars or phase == "closed":
        st.altair_chart(_bars(sc, counts, phase == "revealed"), width="stretch")


def presenter_view(unlocked: bool | None = None) -> None:
    st.markdown(PRESENTER_CSS, unsafe_allow_html=True)
    if unlocked is False:
        st.subheader("Shift Happens — presenter screen")
        st.info("Unlock instructor tools in the sidebar (» at the top left) to run the "
                "presenter screen. Students joining by QR code don't need this.")
        return
    if unlocked is None and not _passcode_ok():
        return

    new_order = _deck_settings()
    code = st.query_params.get("room")
    if new_order or not get_room(code):
        code = create_room(new_order or list(DECKS[DEFAULT_DECK]["ids"]))
        st.query_params["present"] = "1"
        st.query_params["room"] = code
        st.rerun()

    room = get_room(code)
    sc = SCENARIO_BY_ID[room["order"][room["pos"]]]
    phase = room["phase"]

    # ---- header: question | graph | join info, all on one screen
    has_graph = has_exhibit(sc) or (sc.get("graph") != "none" and phase == "revealed")
    if has_graph:
        left, mid, right = st.columns([4.2, 4.2, 1.3], gap="medium")
    else:
        (left, right), mid = st.columns([3, 1], gap="large"), None
    compact = " sh-compact" if has_graph else ""
    with left:
        st.markdown(
            f"<div class='sh-q-kind'>Question {room['pos'] + 1} of {len(room['order'])}"
            f" · {KIND_LABELS[sc['kind']]}</div>"
            f"<div class='sh-q-market{compact}'>Market: {sc['market']}</div>"
            f"<div class='sh-q-text{compact}'>{sc['text']}</div>",
            unsafe_allow_html=True,
        )
        for i, opt in enumerate(sc["options"]):
            mark = "✅ " if phase == "revealed" and i == sc["answer"] else ""
            st.markdown(f"<div class='sh-opt{compact}'>{mark}<b>{LETTERS[i]}.</b> {opt}</div>",
                        unsafe_allow_html=True)
    if mid is not None:
        with mid:
            show_graph(sc, revealed=phase == "revealed", table=False)
    with right:
        base = _base_url()
        extra = "".join(f"{k}={v}&" for k, v in _LINK_PARAMS.items())
        join_url = f"{base}/?{extra}room={code}" if base else None
        if join_url:
            qr = _qr_png(join_url)
            if qr:
                st.image(qr, width="stretch")
        st.markdown(f"<div style='text-align:center'>Room<br>"
                    f"<span class='sh-room'>{code}</span></div>", unsafe_allow_html=True)
        if join_url:
            st.caption(join_url)
        else:
            st.caption("Set `app_url` in secrets to show a QR code.")

    # ---- controls
    st.divider()
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    if c1.button("◀ Prev", width="stretch", disabled=room["pos"] == 0):
        go_to(code, room["pos"] - 1)
        st.rerun()
    if phase == "open":
        if c2.button("⏸ Close voting", width="stretch"):
            update_room(code, phase="closed")
            st.rerun()
    elif c2.button("▶ Reopen voting", width="stretch"):
        update_room(code, phase="open")
        st.rerun()
    if c3.button("✅ Reveal", type="primary", width="stretch",
                 disabled=phase == "revealed"):
        update_room(code, phase="revealed")
        st.rerun()
    if c4.button("Next ▶", width="stretch",
                 disabled=room["pos"] >= len(room["order"]) - 1):
        go_to(code, room["pos"] + 1)
        st.rerun()
    if c5.button("↺ Clear votes", width="stretch"):
        reset_votes(code, sc["id"])
        st.rerun()
    show_live = c6.toggle("Live bars", value=False,
                          help="Off by default so early votes don't steer the room.")

    # ---- live tally + reveal
    tally_col, why_col = st.columns([1, 1], gap="large")
    with tally_col:
        _presenter_live(code, show_live)
    with why_col:
        if phase == "revealed":
            st.info(sc["why"])
            show_table(sc)

    # ---- end-of-class summary (aggregate counts only)
    with st.expander("Class summary"):
        df = results_table(room)
        st.dataframe(df, hide_index=True, width="stretch")
        st.download_button("Download summary CSV", df.to_csv(index=False).encode(),
                           file_name=f"shift_happens_{code}.csv", mime="text/csv")


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
_LINK_PARAMS: dict[str, str] = {}


def render(unlocked: bool | None = None, link_params: dict | None = None) -> None:
    """unlocked: the host app's instructor unlock (None = use this file's own
    optional passcode). link_params: extra query params for the students' join
    link, e.g. {"game": "shifts"} so phones open straight to this game."""
    _LINK_PARAMS.clear()
    _LINK_PARAMS.update(link_params or {})
    qp = st.query_params
    if qp.get("present"):
        presenter_view(unlocked)
    elif qp.get("room"):
        student_view(qp.get("room"))
    else:
        st.title("Shift Happens")
        st.write("Supply & demand shift scenarios with phone voting.")
        a, b = st.columns(2)
        with a:
            st.subheader("Student")
            student_view(None)
        with b:
            st.subheader("Instructor")
            if st.button("Open presenter screen", width="stretch"):
                st.query_params["present"] = "1"
                st.rerun()


if __name__ == "__main__":
    st.set_page_config(page_title="Shift Happens", page_icon="📈", layout="wide")
    render()
