"""Scenario bank for Shift Happens.

Each scenario:
  id       short unique key
  kind     "curve" (which curve shifts?), "outcome" (what happens to P and Q?),
           "double" (two shifts at once), or "trap" (shift vs. movement along)
  market   the market being analyzed (shown in bold)
  text     the news event students read
  options  answer choices (2-5)
  answer   index of the correct option
  d, s     horizontal shift of demand / supply for the reveal graph
           (+ = right / increase, - = left / decrease, 0 = no shift)
  graph    optional "move" = draw a movement along demand instead of a shift
  why      one- or two-sentence explanation shown on reveal

Numeric questions (kinds "surplus" and "control") use the MARKET below instead of
d/s and carry  num=dict(control=None | ("ceiling", price) | ("floor", price),
shade="eq" | "cs" | "ps" | "ts" | "all", labels="intercepts" | "points").
Government questions (kinds "tax", "subsidy", "externality") use the same MARKET with
  control=("tax" | "subsidy", amount, "sellers" | "buyers")   per-crate wedge
          ("externality", e)       e > 0: $e benefit to others per crate (MSB line)
                                   e < 0: $|e| cost to others per crate (MSC line)
          ("externality_fix", e)   same, plus the per-crate tax/subsidy that corrects it
and optional pre="market" to hide the policy on the question graph until the reveal.
A question with graph="none" shows no graph at all.

No equations are shown: the graph (with gridlines) appears with the question and
labels the intercepts, plus the corner points of the triangles when
labels="points", so students compute areas from those. The reveal shades CS, PS
and deadweight loss with dollar values worked out by the app.

Edit freely: add, remove, or reword. The app picks up whatever is in SCENARIOS.
"""

CURVE = [
    "Demand increases (shifts right)",
    "Demand decreases (shifts left)",
    "Supply increases (shifts right)",
    "Supply decreases (shifts left)",
]

OUTCOME = [
    "Price ↑, Quantity ↑",
    "Price ↑, Quantity ↓",
    "Price ↓, Quantity ↑",
    "Price ↓, Quantity ↓",
]

DOUBLE = [
    "Price ↑, Quantity ambiguous",
    "Price ↓, Quantity ambiguous",
    "Price ambiguous, Quantity ↑",
    "Price ambiguous, Quantity ↓",
]

TRAP = CURVE[:3] + ["No shift — a movement along the demand curve"]

KIND_LABELS = {
    "curve": "Which curve shifts?",
    "outcome": "Price & quantity",
    "double": "Double shift",
    "trap": "Shift or movement?",
    "surplus": "Surplus",
    "control": "Price controls",
    "tax": "Taxes",
    "subsidy": "Subsidies",
    "externality": "Externalities",
    "elasticity": "Elasticity & revenue",
    "costs": "Costs & output",
    "monopoly": "Monopoly & MR",
    "segmentation": "Market segmentation",
}

# Groups for the deck picker on the presenter screen. A list picks question types
# (peaches market only); a dict with "ids" is a fixed deck in that order.
# REVIEW_IDS is defined at the bottom of this file and filled in there.
REVIEW_IDS: list[str] = []
DECKS = {
    "Exam review": {"ids": REVIEW_IDS},
    "Taxes, subsidies & externalities": ["tax", "subsidy", "externality"],
    "Shifts": ["curve", "trap", "outcome", "double"],
    "Surplus & price controls": ["surplus", "control"],
}

# The numeric case (used to draw the graph; students never see the equations):
# linear demand P = a - b*Q and supply P = c + d*Q.
# Equilibrium: P = $8, Q = 12.  CS = $72, PS = $36, total = $108.
MARKET = dict(
    name="Peaches at the Pasco farmers' market",
    q_unit="crates per day",
    a=20, b=1,      # demand  P = 20 - Q
    c=2, d=0.5,     # supply  P = 2 + 0.5Q
)

# A second market for the exam review deck, so its numbers differ from the
# peaches questions. Equilibrium: P = $7, Q = 10.  CS = $50, PS = $25, total = $75.
CHERRY_MARKET = dict(
    name="Cherries at the Kennewick farmers' market",
    q_unit="crates per day",
    a=17, b=1,      # demand  P = 17 - Q
    c=2, d=0.5,     # supply  P = 2 + 0.5Q
)
MARKET["unit_word"] = CHERRY_MARKET["unit_word"] = "crates"
MARKETS = {"peaches": MARKET, "cherries": CHERRY_MARKET}

CEILING_OUTCOME = [
    "Shortage of 6 crates",
    "Surplus of 6 crates",
    "Shortage of 4 crates",
    "No effect: the ceiling isn't binding",
]
FLOOR_OUTCOME = [
    "Surplus (excess supply) of 6 crates",
    "Shortage of 6 crates",
    "Surplus (excess supply) of 2 crates",
    "No effect: the floor isn't binding",
]

SCENARIOS = [
    # ---------- Which curve shifts? ----------
    dict(id="iced_coffee", kind="curve", market="Iced coffee in the Tri-Cities",
         text="A week-long heat wave hits eastern Washington.",
         options=CURVE, answer=0, d=3, s=0,
         why="Weather changes buyers' tastes and preferences: more people want iced coffee at every price, so demand shifts right."),
    dict(id="apple_frost", kind="curve", market="Washington apples",
         text="A late spring frost kills a large share of the apple blossoms in the Yakima Valley.",
         options=CURVE, answer=3, d=0, s=-3,
         why="Fewer apples can be grown at any price: a natural event reduces the number of apples producers can bring to market, so supply shifts left."),
    dict(id="cherry_robot", kind="curve", market="Sweet cherries",
         text="A new robotic harvester cuts the labor cost of picking cherries by 30%.",
         options=CURVE, answer=2, d=0, s=3,
         why="Better technology lowers the cost of production, so growers are willing to sell more at every price: supply shifts right."),
    dict(id="energy_drink", kind="curve", market="Energy drinks",
         text="A widely reported study links daily energy-drink use to heart problems in young adults.",
         options=CURVE, answer=1, d=-3, s=0,
         why="Information that changes tastes and preferences lowers how much buyers want at every price: demand shifts left."),
    dict(id="buns", kind="curve", market="Hot dog buns",
         text="Grocery stores slash the price of hot dogs for the Fourth of July.",
         options=CURVE, answer=0, d=3, s=0,
         why="Hot dogs and buns are complements. Cheaper hot dogs mean more hot dogs bought, and more buns wanted at every bun price: demand for buns shifts right."),
    dict(id="coke", kind="curve", market="Coca-Cola",
         text="PepsiCo raises the price of Pepsi by 20%.",
         options=CURVE, answer=0, d=3, s=0,
         why="Pepsi and Coke are substitutes. When Pepsi gets pricier, some buyers switch to Coke: demand for Coke shifts right."),
    dict(id="used_cars", kind="curve", market="Used cars",
         text="A recession lowers household incomes across the region.",
         options=CURVE, answer=0, d=3, s=0,
         why="Used cars are typically an inferior good: when income falls, people trade down from new cars, so demand for used cars shifts right. (The trap is assuming every demand falls in a recession.)"),
    dict(id="vape_tax", kind="curve", market="Vape cartridges",
         text="The state adds a $1 excise tax on every vape cartridge, collected from sellers.",
         options=CURVE, answer=3, d=0, s=-3,
         why="A per-unit tax on sellers raises their cost of supplying each unit, so supply shifts left (up by the amount of the tax)."),
    dict(id="soybeans", kind="curve", market="Soybeans",
         text="The price of corn jumps after a surge in ethanol demand.",
         options=CURVE, answer=3, d=0, s=-3,
         why="Corn and soybeans compete for the same farmland (substitutes in production). Higher corn prices pull acres into corn, so soybean supply shifts left."),
    dict(id="gas_expect", kind="curve", market="Gasoline today",
         text="News reports say gas prices will jump sharply starting next week.",
         options=CURVE, answer=0, d=3, s=0,
         why="Buyers' expectations of a higher future price make them fill up now: today's demand shifts right."),

    # ---------- Shift or movement? ----------
    dict(id="concert", kind="trap", market="Concert tickets",
         text="The promoter raises ticket prices, and fewer fans buy tickets.",
         options=TRAP, answer=3, d=0, s=0, graph="move",
         why="A change in the good's own price never shifts its demand curve. Fans move up along the existing demand curve to a smaller quantity demanded."),
    dict(id="coffee_price", kind="trap", market="Starbucks lattes",
         text="Starbucks puts lattes on sale for half price, and lines get longer.",
         options=TRAP, answer=3, d=0, s=0, graph="move_down",
         why="Again the good's own price changed: that's a movement down along the demand curve to a larger quantity demanded, not a shift."),

    # ---------- Price & quantity ----------
    dict(id="wineries", kind="outcome", market="Local wine",
         text="Twenty new wineries open in Benton County over two years.",
         options=OUTCOME, answer=2, d=0, s=3,
         why="More sellers shifts supply right. Moving down along demand, price falls and quantity rises."),
    dict(id="boots", kind="outcome", market="Brand X boots",
         text="A pop star wears Brand X boots on a world tour, and the photos go viral.",
         options=OUTCOME, answer=0, d=3, s=0,
         why="Tastes shift demand right. Moving up along supply, both equilibrium price and quantity rise."),
    dict(id="burgers", kind="outcome", market="Fast-food burgers",
         text="A higher minimum wage raises labor costs at fast-food restaurants.",
         options=OUTCOME, answer=1, d=0, s=-3,
         why="Higher input costs shift supply left. Moving up along demand, price rises and quantity falls."),
    dict(id="parking", kind="outcome", market="Downtown parking",
         text="Many employers switch to permanent remote work, and commuting drops.",
         options=OUTCOME, answer=3, d=-3, s=0,
         why="Fewer commuters shifts demand left. Moving down along supply, both price and quantity fall."),

    # ---------- Double shifts ----------
    dict(id="pizza", kind="double", market="Pizza",
         text="Football season starts (more pizza parties) at the same time cheese prices spike.",
         options=DOUBLE, answer=0, d=3, s=-2,
         why="Demand right pushes P and Q up; supply left pushes P up and Q down. Price rises for sure; the change in quantity depends on which shift is bigger."),
    dict(id="solar", kind="double", market="Rooftop solar panels",
         text="Panel manufacturing costs fall, and the state also launches a rebate for homeowners who install solar.",
         options=DOUBLE, answer=2, d=3, s=3,
         why="Both shifts push quantity up. Demand right raises price, supply right lowers it, so the price change is ambiguous."),
    dict(id="hay", kind="double", market="Hay",
         text="A drought cuts the hay harvest, and fewer families are keeping horses.",
         options=DOUBLE, answer=3, d=-2, s=-3,
         why="Both shifts push quantity down. Supply left raises price, demand left lowers it, so the price change is ambiguous."),
    dict(id="evs", kind="double", market="Electric vehicles",
         text="Battery costs fall sharply while gasoline gets much cheaper.",
         options=DOUBLE, answer=1, d=-2, s=3,
         why="Supply right lowers P and raises Q; cheaper gas (a substitute's operating cost) shifts EV demand left, lowering P and Q. Price falls for sure; quantity is ambiguous."),
]


_M = MARKET["name"]

SCENARIOS += [
    # ---------- Surplus at equilibrium ----------
    dict(id="num_eq", kind="surplus", market=_M,
         text="Read the graph: what are the equilibrium price and quantity?",
         options=["P = $8, Q = 12", "P = $12, Q = 8", "P = $10, Q = 10", "P = $8, Q = 14"],
         answer=0, num=dict(control=None, shade="eq", labels="intercepts"),
         why="The curves cross at Q = 12 crates and P = $8. Every surplus triangle starts from this point."),
    dict(id="num_cs", kind="surplus", market=_M,
         text="How much consumer surplus is there at equilibrium?",
         options=["$72", "$144", "$36", "$96"],
         answer=0, num=dict(control=None, shade="cs", labels="points"),
         why="CS is the triangle under demand and above the price. Base: 12 crates. Height: from the $20 "
             "intercept down to $8, so $12. ½ × 12 × $12 = $72. ($144 forgets the ½.)"),
    dict(id="num_ps", kind="surplus", market=_M,
         text="How much producer surplus is there at equilibrium?",
         options=["$36", "$72", "$48", "$18"],
         answer=0, num=dict(control=None, shade="ps", labels="points"),
         why="PS is the triangle above supply and below the price. Base: 12 crates. Height: from $8 down to "
             "the $2 intercept, so $6. ½ × 12 × $6 = $36."),
    dict(id="num_ts", kind="surplus", market=_M,
         text="What is total surplus (CS + PS) at equilibrium, and is there any deadweight loss?",
         options=["$108, no deadweight loss", "$108, plus $12 deadweight loss",
                  "$72, no deadweight loss", "$144, no deadweight loss"],
         answer=0, num=dict(control=None, shade="ts", labels="points"),
         why="$72 + $36 = $108. The competitive equilibrium trades every crate worth more to a buyer than it "
             "costs a seller, so nothing is lost."),

    # ---------- Price ceiling ----------
    dict(id="ceil_effect", kind="control", market=_M,
         text="After a bad harvest, the city caps peach prices at $6 per crate. What happens?",
         options=CEILING_OUTCOME, answer=0, num=dict(control=("ceiling", 6), shade="all", labels="points"),
         why="Follow the $6 line: it meets supply at 8 crates and demand at 14. Buyers want 14 but sellers "
             "offer only 8. Shortage = 14 − 8 = 6, and only 8 crates actually trade."),
    dict(id="ceil_winlose", kind="control", market=_M,
         text="With the $6 price ceiling, who wins and who loses, and by how much? (Assume the 8 crates go "
              "to the buyers who value them most.)",
         options=["Consumers +$8, producers −$20", "Consumers +$20, producers −$20",
                  "Consumers −$8, producers +$20", "Consumers +$16, producers −$16"],
         answer=0, num=dict(control=("ceiling", 6), shade="all", labels="points"),
         why="Consumers gain $16 on the 8 crates they still buy ($2 off each) but lose the $8 triangle on the "
             "4 crates no longer sold: net +$8 (CS $72 → $80). Producers lose $20 (PS $36 → $16)."),
    dict(id="ceil_dwl", kind="control", market=_M,
         text="How big is the deadweight loss from the $6 price ceiling?",
         options=["$12", "$6", "$24", "$0, the shortage is just a transfer"],
         answer=0, num=dict(control=("ceiling", 6), shade="all", labels="points"),
         why="The 4 crates between Q = 8 and Q = 12 no longer trade. At Q = 8 buyers value a crate at $12 and it "
             "costs $6 to supply: ½ × 4 × ($12 − $6) = $12. Check: $108 − ($80 + $16) = $12."),
    dict(id="ceil_loose", kind="control", market=_M,
         text="Instead, suppose the city caps the price at $10 per crate. What happens?",
         options=["Nothing: price stays $8 and 12 crates trade", "Shortage of 6 crates",
                  "Surplus of 6 crates", "Price rises to the $10 cap"],
         answer=0, num=dict(control=("ceiling", 10), shade="all", labels="points"),
         why="A ceiling above the equilibrium price doesn't bind. The market still clears at $8, so CS, PS and "
             "total surplus are unchanged."),

    # ---------- Price floor ----------
    dict(id="floor_effect", kind="control", market=_M,
         text="To support growers, the state sets a minimum price of $10 per crate. What happens?",
         options=FLOOR_OUTCOME, answer=0, num=dict(control=("floor", 10), shade="all", labels="points"),
         why="Follow the $10 line: it meets demand at 10 crates and supply at 16. Sellers offer 16 but buyers "
             "want only 10. 6 crates go unsold, and only 10 trade."),
    dict(id="floor_winlose", kind="control", market=_M,
         text="With the $10 price floor, who wins and who loses, and by how much? (Assume the lowest-cost "
              "growers make the 10 sales and nobody buys the unsold crates.)",
         options=["Producers +$19, consumers −$22", "Producers +$22, consumers −$22",
                  "Producers +$20, consumers −$20", "Producers −$19, consumers +$22"],
         answer=0, num=dict(control=("floor", 10), shade="all", labels="points"),
         why="CS shrinks to the triangle above $10: ½ × 10 × ($20 − $10) = $50, down $22 from $72. "
             "PS rises from $36 to $55 (+$19): growers gain $20 on the 10 crates still sold ($2 more each) and "
             "lose $1 on the 2 crates no longer sold."),
    dict(id="floor_dwl", kind="control", market=_M,
         text="How big is the deadweight loss from the $10 price floor?",
         options=["$3", "$6", "$12", "$22"],
         answer=0, num=dict(control=("floor", 10), shade="all", labels="points"),
         why="Crates 11 and 12 no longer trade. At Q = 10 buyers value a crate at $10 and it costs $7: "
             "½ × 2 × ($10 − $7) = $3. Check: $108 − ($50 + $55) = $3."),
    dict(id="floor_loose", kind="control", market=_M,
         text="Instead, suppose the state sets the minimum price at $6 per crate. What happens?",
         options=["Nothing: price stays $8 and 12 crates trade", "Surplus of 4 crates",
                  "Shortage of 6 crates", "Price falls to the $6 floor"],
         answer=0, num=dict(control=("floor", 6), shade="all", labels="points"),
         why="A floor below the equilibrium price doesn't bind. The market still clears at $8."),
]


# ----------------------------------------------------------------------------
# Government in the peaches market: taxes, subsidies, externalities.
# These go FIRST in the deck (see SCENARIOS[:0] below). Same market as above:
# no policy = 12 crates at $8, CS $72, PS $36, total $108.
# Order: tax mechanics -> incidence -> revenue -> winners/losers -> DWL ->
# statutory vs. economic incidence; subsidies as the mirror image; then
# externalities, where the very same $3 tax and $3 subsidy fix a $3 DWL.
# ----------------------------------------------------------------------------
GOV_SCENARIOS = [
    # ---------- Taxes ----------
    dict(id="tax_shift", kind="tax", market=_M,
         text="The city puts a $3-per-crate tax on peaches. Growers must pay it on every crate they sell. "
              "How does the tax show up on the graph?",
         options=["Supply shifts up by $3 at every quantity (a decrease in supply)",
                  "Demand shifts down by $3 at every quantity",
                  "Supply shifts down by $3 (an increase in supply)",
                  "Nothing shifts; the price just rises by $3"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="eq", labels="intercepts", pre="market"),
         why="To sell a crate, growers now need $3 more than before to cover the tax. Every point on supply "
             "moves up $3, so the new curve starts at $5 instead of $2. Shoppers' willingness to pay hasn't "
             "changed, so demand stays put."),
    dict(id="tax_qp", kind="tax", market=_M,
         text="With the $3 tax, how many crates sell, what do shoppers pay, and what do growers keep?",
         options=["10 crates; shoppers pay $10, growers keep $7",
                  "12 crates; shoppers pay $11, growers keep $8",
                  "10 crates; shoppers pay $11, growers keep $8",
                  "9 crates; shoppers pay $11, growers keep $8"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="eq", labels="intercepts"),
         why="S + tax crosses demand at 10 crates and $10. That's what shoppers pay. Growers send $3 to the "
             "city and keep $7, which is right on the original supply curve at 10 crates. The price does not "
             "rise by the full $3."),
    dict(id="tax_incidence", kind="tax", market=_M,
         text="The law says growers pay the $3 tax. Who actually bears it?",
         options=["Shoppers bear $2 and growers bear $1 of each $3",
                  "Growers bear all $3, because the law says they pay it",
                  "Shoppers bear all $3, because growers pass it on",
                  "Each side bears $1.50"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="eq", labels="points"),
         why="Shoppers' price rose from $8 to $10 ($2). Growers' take-home price fell from $8 to $7 ($1). "
             "Demand is the steeper curve: shoppers respond less to price than growers do, so they carry "
             "more of the tax."),
    dict(id="tax_revenue", kind="tax", market=_M,
         text="How much does the $3 tax raise for the city per day?",
         options=["$30", "$36", "$24", "$15"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="all", labels="points"),
         why="Revenue is the rectangle between $10 and $7, out to 10 crates: $3 × 10 = $30. "
             "$36 uses the old 12 crates, but the tax itself stopped 2 crates from selling."),
    dict(id="tax_winlose", kind="tax", market=_M,
         text="Compared with no tax, how much do shoppers and growers lose?",
         options=["Shoppers −$22, growers −$11",
                  "Shoppers −$20, growers −$10",
                  "Shoppers −$24, growers −$12",
                  "Shoppers −$30, growers $0"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="all", labels="points"),
         why="CS shrinks from $72 to ½ × 10 × ($20 − $10) = $50, a loss of $22. PS shrinks from $36 to "
             "½ × 10 × ($7 − $2) = $25, a loss of $11. Together they lose $33, but the city collects only $30."),
    dict(id="tax_dwl", kind="tax", market=_M,
         text="How big is the deadweight loss from the $3 tax?",
         options=["$3", "$6", "$30", "$0, because the city gets the money"],
         answer=0, num=dict(control=("tax", 3, "sellers"), shade="all", labels="points"),
         why="Crates 11 and 12 no longer sell, even though shoppers valued them more than they cost to grow. "
             "The triangle runs from 10 to 12 crates, between $10 and $7: ½ × 2 × $3 = $3. "
             "Check: $108 − ($50 + $25 + $30) = $3. The $30 of revenue is transferred, not lost; the $3 is lost."),
    dict(id="tax_buyers", kind="tax", market=_M,
         text="Instead, the city collects the $3 tax from shoppers as they leave the market. "
              "Compared with taxing growers, what changes?",
         options=["Nothing that matters: still 10 crates, shoppers pay $10 in all, growers keep $7",
                  "Shoppers now bear the whole $3",
                  "Growers now bear the whole $3",
                  "More crates sell, because growers aren't taxed"],
         answer=0, num=dict(control=("tax", 3, "buyers"), shade="all", labels="points"),
         why="Now demand shifts down $3 instead of supply shifting up. Shoppers pay growers $7 at the stall "
             "plus $3 at the exit, $10 in all, and 10 crates sell. Same split, same $30 revenue, same $3 "
             "deadweight loss. Who the law taxes doesn't decide who bears the tax."),

    # ---------- Subsidies ----------
    dict(id="sub_qp", kind="subsidy", market=_M,
         text="Instead of a tax, the state pays growers $3 for every crate they sell. How many crates sell, "
              "what do shoppers pay, and what do growers receive in all?",
         options=["14 crates; shoppers pay $6, growers receive $9",
                  "12 crates; shoppers pay $5, growers receive $8",
                  "14 crates; shoppers pay $5, growers receive $8",
                  "15 crates; shoppers pay $5, growers receive $8"],
         answer=0, num=dict(control=("subsidy", 3, "sellers"), shade="eq", labels="intercepts"),
         why="Supply shifts down $3. The new curve crosses demand at 14 crates and $6, which is what shoppers "
             "pay. Growers get $6 + $3 = $9, right on the original supply curve at 14 crates. Shoppers' price "
             "falls by $2, not the full $3."),
    dict(id="sub_cost", kind="subsidy", market=_M,
         text="How much does the $3 subsidy cost taxpayers per day?",
         options=["$42", "$36", "$39", "$28"],
         answer=0, num=dict(control=("subsidy", 3, "sellers"), shade="all", labels="points"),
         why="$3 on each of the 14 crates sold: the rectangle between $9 and $6 out to 14 crates is $42. "
             "$36 uses the old 12 crates, but the subsidy itself made more crates sell."),
    dict(id="sub_winlose", kind="subsidy", market=_M,
         text="How much do shoppers and growers gain from the subsidy?",
         options=["Shoppers +$26, growers +$13",
                  "Shoppers +$28, growers +$14",
                  "Shoppers +$21, growers +$21",
                  "Shoppers $0, growers +$42"],
         answer=0, num=dict(control=("subsidy", 3, "sellers"), shade="all", labels="points"),
         why="CS grows from $72 to ½ × 14 × ($20 − $6) = $98 (+$26). PS grows from $36 to "
             "½ × 14 × ($9 − $2) = $49 (+$13). The checks go to growers, but shoppers get two-thirds of the gain."),
    dict(id="sub_dwl", kind="subsidy", market=_M,
         text="Shoppers and growers gain $39 together, but the subsidy costs $42. What is the $3 difference?",
         options=["Deadweight loss: crates 13 and 14 cost more to grow than shoppers value them",
                  "The cost of running the program",
                  "Nothing; it's rounding, and the subsidy pays for itself",
                  "Profit the state keeps"],
         answer=0, num=dict(control=("subsidy", 3, "sellers"), shade="all", labels="points"),
         why="Between 12 and 14 crates, growing a crate costs up to $9 but shoppers value it as low as $6. "
             "The subsidy pays for crates that aren't worth their cost: ½ × 2 × $3 = $3. Like a tax, a subsidy "
             "causes a deadweight loss in a market that was already efficient. Next: when that changes."),

    # ---------- Externalities ----------
    dict(id="ext_which", kind="externality", market=_M, graph="none",
         text="Which of these is an externality in the peach market?",
         options=["Spray from an orchard drifts onto a neighbor's garden and hurts her bees",
                  "A late frost raises the price shoppers pay for peaches",
                  "Growers pay more for the crates they pack peaches in",
                  "Shoppers pay the city's $3 tax on each crate"],
         answer=0,
         why="An externality is a cost or benefit that lands on someone outside the sale. The neighbor "
             "didn't buy or sell peaches, but she pays part of the cost of growing them. The other three all "
             "fall on buyers or sellers, and prices already reflect them."),
    dict(id="ext_neg", kind="externality", market=_M,
         text="Suppose the spraying for each crate costs neighbors $3 (the MSC line adds that cost to supply). "
              "What is the best quantity for society, and what does the market produce on its own?",
         options=["Best is 10 crates; the market produces 12",
                  "Best is 12 crates; the market already produces it",
                  "Best is 14 crates; the market produces 12",
                  "Best is 9 crates; the market produces 12"],
         answer=0, num=dict(control=("externality", -3), shade="all", labels="intercepts"),
         why="The marginal social cost is supply plus $3, starting at $5. It crosses demand at 10 crates. "
             "Growers don't pay the neighbors' cost, so the market goes on to 12. Crates 11 and 12 cost "
             "society more than shoppers value them: a $3 deadweight loss (½ × 2 × $3)."),
    dict(id="ext_neg_fix", kind="externality", market=_M,
         text="With that $3 cost to neighbors, the city adds the same $3-per-crate tax on growers from earlier. "
              "What does the tax do now?",
         options=["Moves the market to 10 crates and removes the $3 deadweight loss",
                  "Creates a $3 deadweight loss, just like before",
                  "Nothing, because the neighbors don't get the money",
                  "Cuts the market too far, to 8 crates"],
         answer=0, num=dict(control=("externality_fix", -3), shade="all", labels="intercepts"),
         why="The tax makes growers pay for the harm to neighbors, so S + tax lands right on the MSC line and "
             "the market stops at the best quantity, 10 crates. Earlier this same tax wasted $3; here it removes "
             "$3 of waste and still raises $30. A tax that corrects an externality is called a Pigouvian tax."),
    dict(id="ext_pos", kind="externality", market=_M,
         text="Now suppose instead that each crate eaten brings a $3 benefit to other people, such as healthier "
              "kids and lower public health costs (the MSB line). What is the best quantity for society, and "
              "what does the market produce?",
         options=["Best is 14 crates; the market produces 12",
                  "Best is 12 crates; the market already produces it",
                  "Best is 10 crates; the market produces 12",
                  "Best is 15 crates; the market produces 12"],
         answer=0, num=dict(control=("externality", 3), shade="all", labels="intercepts"),
         why="The marginal social benefit is demand plus $3, starting at $23. It crosses supply at 14 crates. "
             "Shoppers count only their own benefit, so the market stops at 12. Crates 13 and 14 are worth "
             "more to society than they cost, but nobody grows them: a $3 deadweight loss (½ × 2 × $3)."),
    dict(id="ext_pos_fix", kind="externality", market=_M,
         text="With that $3 benefit to others, the state adds the $3-per-crate subsidy from earlier. "
              "What does it do now?",
         options=["Moves the market to 14 crates and removes the $3 deadweight loss",
                  "Creates a $3 deadweight loss, just like before",
                  "Nothing, because the benefit goes to people who aren't buying",
                  "Overshoots to 16 crates"],
         answer=0, num=dict(control=("externality_fix", 3), shade="all", labels="intercepts"),
         why="The subsidy pays buyers and sellers for the benefit they create for others, so the market lands "
             "at the best quantity, 14 crates. Earlier this same subsidy wasted $3; here it removes $3 of waste. "
             "Whether a tax or subsidy helps depends on whether the market is missing a cost or benefit."),
]
SCENARIOS[:0] = GOV_SCENARIOS  # government questions come first in the deck


def _rotate_options(sc: dict, key_letter: str | None = None) -> None:
    """The numeric questions above list the right answer first, for easy editing.
    Rotate each one by a fixed offset so the answer key isn't always A
    (or so the correct answer lands on key_letter)."""
    n = len(sc["options"])
    k = (-"ABCDE".index(key_letter)) % n if key_letter else sum(map(ord, sc["id"])) % n
    sc["options"] = sc["options"][k:] + sc["options"][:k]
    sc["answer"] = (sc["answer"] - k) % n


# Government deck: a balanced answer key, four of each letter.
for _s, _key in zip(GOV_SCENARIOS, "BDACCADBACDBDBAC"):
    _rotate_options(_s, _key)
for _s in SCENARIOS:
    if "num" in _s and _s not in GOV_SCENARIOS:
        _rotate_options(_s)


# ----------------------------------------------------------------------------
# Exam review: 28 questions, roughly easiest to hardest. The default deck.
# New scenarios and new numbers so nothing repeats the final exam. Shifts and
# elasticity first, then the cherry graph (surplus, price controls), a
# price-taking tamale truck's cost table, a patent monopoly's MR graph, taxes,
# market segmentation at a movie theater, long-run entry, and externalities.
# Cherry numbers (worked out by the app on reveal):
#   free market 10 crates at $7: CS $50, PS $25
#   $6 ceiling: 8 sold, 11 wanted (shortage 3); CS $56, PS $16, DWL $3
#   $11 floor:  6 sold, 18 offered (12 unsold); DWL $12
#   $3 tax:     8 crates, buyers $9, sellers $6; revenue $24, DWL $3
#   $3 subsidy: 12 crates, buyers $5, sellers $8; cost $36, CS +$22, PS +$11
#   $3 external cost: best 8 crates, market makes 10; $3 tax fixes it
# ----------------------------------------------------------------------------
_C = CHERRY_MARKET["name"]


def _cherry(control, shade, labels="points", **kw):
    return dict(control=control, shade=shade, labels=labels, market="cherries", **kw)


REVIEW_SCENARIOS = [
    dict(id="rv_avocado", kind="trap", market="Avocados",
         text="The grocery store raises the price of avocados from $1 to $2. Nothing else changes, "
              "and shoppers buy fewer avocados.",
         options=TRAP, answer=3, d=0, s=0, graph="move",
         why="Only the avocado's own price changed. Shoppers move up along the same demand curve "
             "to a smaller quantity demanded. Demand itself didn't shift."),
    dict(id="rv_eggs", kind="outcome", market="Eggs",
         text="Bird flu forces egg farms to cull millions of hens.",
         options=OUTCOME, answer=1, d=0, s=-3,
         why="Fewer hens means fewer eggs at every price: supply shifts left. Moving up along demand, "
             "price rises and quantity falls."),
    dict(id="rv_cable", kind="outcome", market="Cable TV subscriptions",
         text="More households cut the cord and switch to streaming services.",
         options=OUTCOME, answer=3, d=-3, s=0,
         why="Streaming is a substitute that viewers now prefer, so demand for cable shifts left. "
             "Moving down along supply, price and quantity both fall."),
    dict(id="rv_eq", kind="surplus", market=_C,
         text="Read the graph: what are the equilibrium price and quantity?",
         options=["P = $7, Q = 10", "P = $10, Q = 7", "P = $7, Q = 12", "P = $8, Q = 10"],
         answer=0, num=_cherry(None, "eq", "intercepts"),
         why="Demand and supply cross at 10 crates and $7. Every surplus question that follows "
             "starts from this point."),
    dict(id="rv_elastic_good", kind="elasticity", market="Price elasticity of demand", graph="none",
         text="Which of these has the most elastic demand?",
         options=["One brand of bottled water at the grocery store", "Insulin for a diabetic patient",
                  "Gasoline over the next week", "Table salt"],
         answer=0,
         why="A single brand of water has many close substitutes on the same shelf, so a small price rise "
             "sends buyers to another brand. Insulin is a necessity, gas is hard to replace in a week, and "
             "salt is a tiny share of the budget: all three are inelastic."),
    dict(id="rv_ramen", kind="curve", market="Instant ramen",
         text="Wages rise across the Tri-Cities, and household incomes go up.",
         options=CURVE, answer=1, d=-3, s=0,
         why="Ramen is an inferior good: when incomes rise, people trade up to other meals. "
             "Demand for ramen shifts left. (The trap is assuming higher income always raises demand.)"),
    dict(id="rv_cs", kind="surplus", market=_C,
         text="How much consumer surplus is there at equilibrium?",
         options=["$50", "$25", "$100", "$35"],
         answer=0, num=_cherry(None, "cs"),
         why="CS is the triangle under demand and above the price. Base: 10 crates. Height: from the $17 "
             "intercept down to $7, so $10. ½ × 10 × $10 = $50. ($25 is producer surplus; $100 forgets the ½.)"),
    dict(id="rv_tr_test", kind="elasticity", market="Burritos from a Columbia Park food truck",
         graph="none",
         text="The truck cuts its burrito price from $10 to $8. It sells more burritos, but its total "
              "revenue falls. What does that say about demand?",
         options=["Demand is inelastic in this price range", "Demand is elastic in this price range",
                  "Demand is unit elastic in this price range",
                  "Nothing; you need the midpoint formula to tell"],
         answer=0,
         why="Total revenue test: when price and total revenue move in the same direction, demand is "
             "inelastic. The extra burritos sold weren't enough to make up for the lower price."),
    dict(id="rv_ceiling", kind="control", market=_C,
         text="The city caps cherry prices at $6 per crate. What happens?",
         options=["Shortage of 3 crates", "Surplus of 3 crates", "Shortage of 1 crate",
                  "No effect: the ceiling isn't binding"],
         answer=0, num=_cherry(("ceiling", 6), "all"),
         why="Follow the $6 line: it meets supply at 8 crates and demand at 11. Buyers want 11 but sellers "
             "offer only 8. Shortage = 11 − 8 = 3, and only 8 crates trade."),
    dict(id="rv_floor", kind="control", market=_C,
         text="Instead, the state sets a minimum price of $11 per crate. How many crates sell, and how many "
              "go unsold?",
         options=["6 sell; 12 go unsold", "10 sell; none go unsold", "18 sell; 12 go unsold",
                  "6 sell; 4 go unsold"],
         answer=0, num=_cherry(("floor", 11), "all"),
         why="Follow the $11 line: it meets demand at 6 crates and supply at 18. Buyers take only 6, "
             "so growers are left with 18 − 6 = 12 unsold crates. (4 is how far the sales fell from 10.)"),
    dict(id="rv_wheat", kind="double", market="Wheat",
         text="Farmers bring in a record harvest at the same time a low-carb diet trend cuts how much "
              "bread people eat.",
         options=DOUBLE, answer=1, d=-2, s=3,
         why="Supply right pushes price down and quantity up; demand left pushes both down. Price falls "
             "for sure; the change in quantity depends on which shift is bigger."),
    dict(id="rv_tax_qp", kind="tax", market=_C,
         text="Back to the free market. The city puts a $3-per-crate tax on cherry growers. How many crates "
              "sell, what do shoppers pay, and what do growers keep?",
         options=["8 crates; shoppers pay $9, growers keep $6",
                  "10 crates; shoppers pay $10, growers keep $7",
                  "8 crates; shoppers pay $10, growers keep $7",
                  "7 crates; shoppers pay $10, growers keep $7"],
         answer=0, num=_cherry(("tax", 3, "sellers"), "eq", "intercepts"),
         why="S + tax starts at $5 and crosses demand at 8 crates and $9: that's what shoppers pay. Growers "
             "send $3 to the city and keep $6. Shoppers' price rose $2 and growers' fell $1, so the price "
             "does not rise by the full tax."),
    dict(id="rv_tax_rev_dwl", kind="tax", market=_C,
         text="With the $3 tax, how much revenue does the city collect, and how big is the deadweight loss?",
         options=["Revenue $24; deadweight loss $3", "Revenue $30; deadweight loss $3",
                  "Revenue $24; no deadweight loss", "Revenue $24; deadweight loss $6"],
         answer=0, num=_cherry(("tax", 3, "sellers"), "all"),
         why="Revenue is $3 × 8 crates = $24 ($30 uses the old 10 crates). Crates 9 and 10 no longer sell: "
             "½ × 2 × $3 = $3 of lost surplus. ($6 forgets the ½.)"),
    dict(id="rv_ceiling_winlose", kind="control", market=_C,
         text="Back to the $6 price ceiling. Who wins and who loses, and by how much? (Assume the 8 crates "
              "go to the buyers who value them most.)",
         options=["Shoppers +$6, growers −$9", "Shoppers +$8, growers −$8",
                  "Shoppers +$9, growers −$9", "Shoppers −$6, growers +$9"],
         answer=0, num=_cherry(("ceiling", 6), "all"),
         why="Shoppers save $1 on each of the 8 crates they still buy (+$8) but lose the small triangle on the "
             "2 crates no longer sold (−$2): net +$6, CS $50 → $56. Growers fall from $25 to $16 (−$9). "
             "Together they lose $3: the deadweight loss."),
    dict(id="rv_subsidy", kind="subsidy", market=_C,
         text="Back to the free market. Instead of a tax, the state pays growers $3 per crate. What does it cost taxpayers, and how "
              "much do shoppers and growers gain together?",
         options=["Costs $36; they gain $33 together", "Costs $30; they gain $30 together",
                  "Costs $36; they gain $36 together", "Costs $36; they gain $39 together"],
         answer=0, num=_cherry(("subsidy", 3, "sellers"), "all"),
         why="12 crates sell (shoppers pay $5, growers get $8), so the subsidy costs $3 × 12 = $36. CS rises "
             "$50 → $72 (+$22) and PS $25 → $36 (+$11): $33 together. The missing $3 is deadweight loss on "
             "crates 11 and 12, which cost more to grow than shoppers value them."),
    dict(id="rv_ext_neg", kind="externality", market=_C,
         text="Back to the free market. Growers run loud wind machines on frosty nights, and the noise costs "
              "neighbors about $3 for every crate grown (the MSC line). What is the best quantity for society, "
              "and what does the market produce?",
         options=["Best is 8 crates; the market makes 10", "Best is 10; the market already makes it",
                  "Best is 12 crates; the market makes 10", "Best is 7 crates; the market makes 10"],
         answer=0, num=_cherry(("externality", -3), "all", "intercepts"),
         why="Marginal social cost is supply plus $3, starting at $5. It crosses demand at 8 crates. Growers "
             "don't pay the neighbors' cost, so the market goes on to 10. Crates 9 and 10 cost society more "
             "than shoppers value them: a $3 deadweight loss."),
    dict(id="rv_ext_fix", kind="externality", market=_C,
         text="With that $3 cost to neighbors, the city adds the same $3-per-crate tax on growers. "
              "What does the tax do now?",
         options=["Moves the market to 8 crates and removes the deadweight loss",
                  "Creates a $3 deadweight loss, like the tax did before",
                  "Nothing, because the neighbors don't get the money",
                  "Cuts the market too far, to 6 crates"],
         answer=0, num=_cherry(("externality_fix", -3), "all", "intercepts"),
         why="The tax makes growers pay for the noise, so S + tax lands on the MSC line and the market stops at "
             "8 crates. Without the externality, this tax wasted $3; here it removes $3 of waste and raises $24. "
             "That's a Pigouvian tax."),
]
# ---- Costs, monopoly, segmentation, elasticity (added for the final review) ----
# Tamale truck, a price taker. FC $20; MC 10, 6, 6, 8, 10, 14, 18.
# At $16: make 6 dozen (MC of the 7th is $18), profit $96 - $74 = $22.
# Long run: entry pushes price to min ATC = $12 at 5 dozen, zero economic profit.
_TAMALE_TC = [20, 30, 36, 42, 50, 60, 74, 92]
TAMALE_TABLE = ("| Dozens per hour | Total cost | Marginal cost | Average total cost |\n"
                "|---:|---:|---:|---:|\n"
                + "\n".join(
                    f"| {q} | ${tc} | "
                    + ("—" if q == 0 else f"${tc - _TAMALE_TC[q - 1]}") + " | "
                    + ("—" if q == 0 else f"${tc / q:.2f}") + " |"
                    for q, tc in enumerate(_TAMALE_TC)))
_TAMALE = "Tamales from a food truck (one of many trucks, so it takes the market price)"

# Patent monopoly: demand P = 22 - Q, MR = 22 - 2Q, MC = ATC = $6.
# MR = MC at 8 (thousand packs), price $14, profit $64; competition would make 16 at $6.
_MONO = dict(a=22, b=1, mc=6, q_unit="thousand packs per month", p_unit="pack")
_DRUG = "AllerGo, a patented allergy medicine (no generics yet)"

# Movie theater: 4 adults will pay up to $15, 6 students up to $8; $2 cost per ticket.
# One price: $8 to all = $60 profit ($15 to adults only = $52). Separate prices: $88.
THEATER_TABLE = ("| Group | Moviegoers | Most each will pay |\n|---|---:|---:|\n"
                 "| Adults | 4 | $15 |\n| Students | 6 | $8 |\n\n"
                 "Each ticket sold costs the theater $2 (cleaning, staff).")
_THEATER = "Tuesday night at the Fairchild movie theater"

REVIEW_SCENARIOS += [
    dict(id="rv_matinee", kind="elasticity", market="Matinee tickets at a Richland theater",
         graph="none",
         text="The theater cuts the matinee price from $12 to $10, and tickets sold rise from 300 to 400. "
              "What does that say about demand?",
         options=["Demand is elastic in this price range", "Demand is inelastic in this price range",
                  "Demand is unit elastic in this price range", "Demand is perfectly inelastic"],
         answer=0,
         why="Revenue went from $12 × 300 = $3,600 to $10 × 400 = $4,000. Price fell and revenue rose: "
             "they moved in opposite directions, so demand is elastic. Buyers responded more than the price cut."),
    dict(id="rv_bus_fares", kind="elasticity", market="Ben Franklin Transit bus fares", graph="none",
         text="The transit agency needs more fare revenue, and its riders' demand is inelastic. "
              "What should it do to fares?",
         options=["Raise fares: riders cut back only a little, so revenue rises",
                  "Lower fares: more riders always means more revenue",
                  "Leave fares alone: elasticity doesn't affect revenue",
                  "Lower fares: inelastic demand means riders are price-sensitive"],
         answer=0,
         why="With inelastic demand, quantity falls by a smaller percentage than price rises, so price and "
             "revenue move together. A fare increase brings in more money (though fewer people ride)."),
    dict(id="rv_tamale_q", kind="costs", market=_TAMALE, graph="table", table=TAMALE_TABLE,
         text="The market price is $16 a dozen. How many dozen should the truck make each hour to "
              "maximize profit?",
         options=["6 dozen", "5 dozen", "7 dozen", "3 dozen"],
         answer=0,
         why="Keep making another dozen as long as its marginal cost is no more than the $16 price. The 6th "
             "dozen costs $14 (worth it); the 7th costs $18 (not worth it). So P = MC at 6. (5 is where ATC is "
             "lowest, but the price, not ATC, decides how much to make.)"),
    dict(id="rv_tamale_profit", kind="costs", market=_TAMALE, graph="table", table=TAMALE_TABLE,
         text="At $16 a dozen and the best output, how much profit does the truck make per hour?",
         options=["$22", "$96", "$24", "$20"],
         answer=0,
         why="Revenue: $16 × 6 = $96. Total cost of 6 dozen: $74. Profit = $96 − $74 = $22, the same as "
             "($16 − $12.33 ATC) × 6. ($96 is revenue, not profit; $20 is the profit at 5 or 7 dozen.)"),
    dict(id="rv_mono_q", kind="monopoly", market=_DRUG, graph="none", mono=_MONO,
         text="The patent holder is the only seller. How much should it produce to maximize profit?",
         options=["8 thousand packs", "16 thousand packs", "11 thousand packs", "14 thousand packs"],
         answer=0,
         why="Profit is highest where marginal revenue equals marginal cost: MR crosses the $6 MC line at 8. "
             "(16 is where demand meets MC, the competitive amount; 11 is where MR = 0, which maximizes "
             "revenue, not profit.)"),
    dict(id="rv_mono_p", kind="monopoly", market=_DRUG, graph="none", mono=_MONO,
         text="Producing that amount, what price does the patent holder charge?",
         options=["$14 per pack", "$6 per pack", "$11 per pack", "$22 per pack"],
         answer=0,
         why="Go up from 8 to the demand curve, not to MR: buyers will pay $14 for 8 thousand packs. Price is "
             "above MC, so profit is ($14 − $6) × 8 = $64, and the units between 8 and 16 that buyers value "
             "above cost are never made: a $32 deadweight loss."),
    dict(id="rv_seg_need", kind="segmentation", market="A climbing gym in Kennewick", graph="none",
         text="The gym wants to charge students less than everyone else. What does it need for that to work?",
         options=["A way to tell the groups apart (like a student ID) and to stop students reselling passes",
                  "Lower costs for serving students than for serving adults",
                  "One price for everyone first, then a discount for anyone who asks",
                  "Many competing gyms nearby charging the same price"],
         answer=0,
         why="Market segmentation needs some pricing power, a way to sort buyers into groups that value the "
             "good differently, and a way to stop the low-price group from reselling to the high-price group. "
             "Costs don't have to differ."),
    dict(id="rv_seg_one", kind="segmentation", market=_THEATER, graph="table", table=THEATER_TABLE,
         text="If the theater must charge everyone the same price, which price maximizes profit, and what "
              "is the profit?",
         options=["$8; profit $60", "$15; profit $52", "$8; profit $80", "$15; profit $60"],
         answer=0,
         why="At $15 only the 4 adults come: 4 × ($15 − $2) = $52. At $8 all 10 come: 10 × ($8 − $2) = $60. "
             "So $8 wins. ($80 forgets the $2 cost of each ticket.)"),
    dict(id="rv_seg_two", kind="segmentation", market=_THEATER, graph="table", table=THEATER_TABLE,
         text="Now the theater checks student IDs: adults pay $15, students pay $8. What is its profit?",
         options=["$88", "$108", "$60", "$52"],
         answer=0,
         why="Adults: 4 × ($15 − $2) = $52. Students: 6 × ($8 − $2) = $36. Total $88, which beats the $60 "
             "from one price by $28. ($108 is revenue, before the $2-per-ticket cost.)"),
    dict(id="rv_tamale_lr", kind="costs", market=_TAMALE, graph="table", table=TAMALE_TABLE,
         text="Trucks earning profit at $16 attract new trucks to the market. In the long run, what price "
              "does the market settle at, and what does this truck earn?",
         options=["$12, with zero economic profit", "$16, the same profit as now",
                  "$6, the lowest marginal cost", "$14, with a smaller profit"],
         answer=0,
         why="Entry adds supply and pushes the price down until profit is gone: price = lowest ATC = $12 "
             "(at 5 dozen). At $12 the truck makes 5 dozen, and revenue $60 just covers its $60 total cost. "
             "Zero economic profit still pays every cost, including the owner's time."),
    dict(id="rv_mono_elastic", kind="monopoly", market=_DRUG, graph="none", mono=_MONO,
         text="On this graph, MR hits zero at 11 thousand packs. A profit-maximizing monopolist with any cost "
              "above zero always produces on which part of its demand curve?",
         options=["The elastic part, where MR is positive", "The inelastic part, where MR is negative",
                  "Exactly the unit elastic point, where MR is zero",
                  "Wherever price is lowest"],
         answer=0,
         why="MR = MC and MC is positive, so MR must be positive. MR is positive only where cutting the price "
             "raises revenue: the elastic part of demand, to the left of 11. Where demand is inelastic, a "
             "monopolist could raise its price, sell less, and gain revenue while saving on costs."),
]

for _sc in REVIEW_SCENARIOS:
    _sc["review"] = True

# Easiest to hardest.
_REVIEW_ORDER = [
    "rv_avocado", "rv_eggs", "rv_cable", "rv_elastic_good", "rv_ramen", "rv_tr_test", "rv_matinee",
    "rv_eq", "rv_cs", "rv_bus_fares", "rv_ceiling", "rv_floor", "rv_wheat",
    "rv_tamale_q", "rv_tamale_profit", "rv_mono_q", "rv_mono_p", "rv_tax_qp", "rv_tax_rev_dwl",
    "rv_seg_need", "rv_seg_one", "rv_seg_two", "rv_ceiling_winlose", "rv_tamale_lr",
    "rv_mono_elastic", "rv_subsidy", "rv_ext_neg", "rv_ext_fix",
]
_by_id = {sc["id"]: sc for sc in REVIEW_SCENARIOS}
assert sorted(_REVIEW_ORDER) == sorted(_by_id), "review order must list every review question once"
REVIEW_SCENARIOS = [_by_id[sid] for sid in _REVIEW_ORDER]

# Balanced key, seven of each letter, no letter more than twice in a row.
# Questions with shared option lists (CURVE, OUTCOME, DOUBLE, TRAP) keep their order.
_REVIEW_KEY = "DBDABDDCBCDDBADCCBABCACAACAB"
for _s, _key in zip(REVIEW_SCENARIOS, _REVIEW_KEY):
    if _s["options"] in (CURVE, OUTCOME, DOUBLE, TRAP):
        assert "ABCDE"[_s["answer"]] == _key, _s["id"]
    else:
        _rotate_options(_s, _key)

SCENARIOS += REVIEW_SCENARIOS
REVIEW_IDS.extend(s["id"] for s in REVIEW_SCENARIOS)
DEFAULT_DECK = "Exam review"

SCENARIO_BY_ID = {s["id"]: s for s in SCENARIOS}

# Light sanity check so a typo in an edit fails loudly at import time.
for _s in SCENARIOS:
    assert 0 <= _s["answer"] < len(_s["options"]), _s["id"]
    assert _s["kind"] in KIND_LABELS, _s["id"]
assert len(SCENARIO_BY_ID) == len(SCENARIOS), "duplicate scenario id"
