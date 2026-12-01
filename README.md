# Classroom Market Games

Projector-run economics games for Principles of Microeconomics, in one Streamlit app.
Pick a game from the sidebar:

- **🍎 Apple Pit Market**: supply and demand. Students get a private buyer card (a value)
  or seller card (a cost), trade crates of apples in an open-outcry pit, and the instructor
  records each trade. The trade tape updates live, and the debrief builds the step supply
  and demand curves from the cards.
- **🌮 Food Truck Friday**: consumer choice. Students spend a budget on tacos and
  smoothies using a points sheet for their eater type; the instructor tallies by show of
  hands. The debrief shows the budget line, the class demand curve for tacos, and the
  substitution and income effects.
- **✈️ Paper Airplane Factory**: production and cost. Each group runs a factory with one
  desk and one pen and adds a worker every round; inspectors count the planes that pass.
  The debrief turns the class's output into MP, AP, MC, AVC, and ATC, and an optional
  second run with more capital compares short-run cost curves.
- **📈 Shift Happens**: supply and demand shifts. A news event goes on the projector
  ("A late frost hits the Yakima Valley..."), students vote A–D on their phones after
  scanning a QR code, and the reveal shows the answer, the before/after graph, and a
  one-line explanation. The presenter screen opens on the **Exam review** deck: 28
  questions from easiest to hardest: shifts, shift vs. movement, elasticity and the total
  revenue test; surplus, a price ceiling and floor, a $3 tax and subsidy and a negative
  externality on a cherries market (10 crates at $7); a price-taking food truck's cost
  table (output from MC, profit, long-run price); a patent monopoly's D/MR/MC graph
  (output from MR = MC, price from demand, why it stays on the elastic part); and market
  segmentation at a movie theater. Balanced A–D key. The other decks stay under Deck settings.
  The government deck has 16 questions on the peaches market:
  a $3-per-crate tax (how it shifts supply, who bears it, revenue, who loses how much,
  deadweight loss, taxing buyers vs. sellers), a $3 subsidy (the mirror image), and
  externalities (a $3 cost to neighbors and a $3 benefit to others, where the same tax and
  subsidy now remove the deadweight loss). Then 20 shift scenarios: which curve shifts,
  shift vs. movement along, price and quantity, and double shifts. A third deck (12 questions) works one market
  on a gridded graph with labeled intercepts and points: consumer and producer surplus,
  then a price ceiling and a price floor (shortage or surplus, who wins and loses by how
  much, deadweight loss, and non-binding controls). The reveal shades CS, PS and DWL with
  dollar values and shows a before/after table.

Each game is a self-contained HTML file. `streamlit_app.py` wraps them and adds:

- **One instructor passcode** (`applesgame`) for every game. Until you unlock it from the
  sidebar, each game's Setup tab (Apple Pit's card values, Food Truck Friday's points
  tables) is hidden. It's a light lock to keep setup details off the projector, not real
  security.
- **Working downloads** for the printable cards/sheets and the results CSVs.
- **A link for each game**: add `?game=apples`, `?game=foodtruck`, `?game=planes`, or `?game=shifts` to the app's address.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy on Streamlit Community Cloud

New app → pick this repo, branch `main`, main file `streamlit_app.py`. No secrets are
needed. To change the passcode later, add `apple_pit_passcode = "something-else"` in the
app's **Settings → Secrets**; it overrides the default.

## Running a class

1. Before class, open the sidebar (» at the top left), pick the game, and unlock with
   `applesgame`. On the Setup tab, set the class size and download the printable cards
   (Apple Pit: **deal a new deck** first), sheets (Food Truck Friday), or the factory kit
   (Paper Airplane Factory).
2. Lock the app again before you put it on the projector.
3. Run the rounds on the first tab, use *Next round…* to change the rules or prices, and
   switch to *Debrief* at the end.

Each game saves its rounds in the instructor's browser (local storage), so a refresh or a
switch between games doesn't lose anything. Each person who opens the app gets their own
separate copy, and nothing about students is stored.

## Running Shift Happens

Shift Happens is a native Streamlit game (`shift_quiz.py`, questions in
`shift_scenarios.py`) rather than an HTML file, because the votes have to travel from
students' phones to the projector.

1. Unlock in the sidebar, pick **📈 Shift Happens**, and click **Open presenter screen**.
   A 4-letter room code and QR code appear. You can lock the sidebar again; the presenter
   screen keeps running.
2. Students scan the QR code (it opens `?game=shifts&room=CODE`). No names or logins:
   each phone gets a random token, so nothing about students is stored.
3. Voting opens on each question. Bars stay hidden until you **Close voting** or
   **Reveal**, so early votes don't steer the room (flip **Live bars** to show them).
4. **Deck settings** picks a deck (**Taxes, subsidies & externalities**, **Shifts**,
   **Surplus & price controls**, or **Everything**), narrows it to question types or
   specific scenarios, and can shuffle. A new presenter screen starts with the government
   questions first.
   On the numeric questions the graph is shown with the question, since
   students need the labeled points to calculate.
   **Class summary** downloads per-question counts and % correct (aggregate only).

Rooms live in the app's memory and last 12 hours. If Community Cloud restarts or the app
goes to sleep, open a fresh presenter screen. If the QR code shows the wrong address, set
`app_url = "https://your-app.streamlit.app"` in Secrets. To edit or add questions, change
`SCENARIOS` in `shift_scenarios.py`. The surplus questions draw from `MARKET` there
(demand intercept $20, supply intercept $2, equilibrium at 12 crates and $8); the app
computes every area from it, so the shading and table always match the curves. The exam
review uses `CHERRY_MARKET` (demand intercept $17, supply intercept $2) the same way; a
numeric question picks its market with `market="cherries"` inside `num`.

## Adding another game

Put the game's HTML file in this folder and add an entry to `GAMES` at the top of
`streamlit_app.py`. (Shift Happens is the exception: it's a Python module, routed near the
bottom of `streamlit_app.py`.) If the game has a Setup tab with the ids `tab-setup` and `view-setup`,
the passcode hides it automatically.
