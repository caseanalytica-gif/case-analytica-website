---
name: paper-bot-run
description: Use when a paper bot routine fires (trade checks 9:45, 10:00, 10:30, 11:00, 11:30; log-only 12:30 and 2:30; late fade 3:30; close 4:10 PM ET weekdays) or the user says "run the bot", asks how the paper bot did, or wants the daily scorecard.
---

# Paper bot run

Paper only: never call any Webull order, account, instruction or
watchlist tool. All commands run from portfolio-model/; rebuild venv first
in a new container.

Every run, first: if trading-bot/ledger.json is missing (new container),
db_list the page's paper_trades with as_file and run
`python3 trading-bot/paper_bot.py restore <that file>`. The page is the
durable record; the ledger file is only a working copy.

## Tick (trade checks 9:45-11:30 ET; log-only at 12:30 and 2:30)
1. Market holiday: say so and stop.
2. Webull get_stock_snapshot (US_INDEX, XSP). Run
   `python3 xsp-atm-model/webull_chain.py plan <date> <XSP>`, fetch each
   batch with get_option_snapshot (US_OPTION), save each result to its own
   file, then `webull_chain.py build /tmp/webull_chain.csv <files>`.
3. `cd xsp-atm-model && ../venv/bin/python atm_model.py --quotes
   /tmp/webull_chain.csv --source "paper bot HHMM"`. Write
   output/quote_log_row.json to the quote log (collection quotes, set).
4. `python3 trading-bot/paper_bot.py tick xsp-atm-model/output/quote_log_row.json --chain /tmp/webull_chain.csv`
   then `paper_bot.py dbrows`. Write every row of
   trading-bot/output/db_rows.json to the XSP Quote Log page (slug
   da44a540-55d9-4679-929c-d5260fc6e826) with db_write set; list
   paper_trades first and pass ifVersion for documents that exist.
   If db_write is refused with "people from outside the user's
   organization can open this artifact", resend the identical call once.
5. Report in a few lines: bought (option, price, sell limit, qty) or the
   skip reason.
   Paper trades are calls only since 2026-12-29 (config sides); a put
   scored UPSIDE is reported but not bought.
   Tick also records a shadow trade: what "any qualifying option, no
   UPSIDE needed" would do (1 contract, no month stops, one a day). It
   never affects real paper P&L; report it on one line.
   Log-only runs (12:30, 2:30): same steps with source "paper bot HHMM
   log"; tick records "outside entry window" and only marks an open
   trade. Report any "Volatility moving fast" warning tick prints
   (context only, never changes a decision).
6. Bot alert email (user, 2026-12-26): only to ijafri308@gmail.com and
   caseanalytica@gmail.com, no other recipient. Send one short email when this run opened a paper
   trade (subject "Paper bot BUY <option> at <price>": option, price,
   sell limit, qty, "paper trade, not a real order") or when an open
   trade's target was hit ("Paper bot SOLD ..."). No email for skips,
   marks, warnings or log-only runs without a fill. If a send fails, say so.
6. First trade check of the day only (9:45), after step 5: open interest
   log (forward test, not a rule). `python3 xsp-atm-model/oi_log.py plan
   <date> <XSP>`, fetch each batch with get_option_snapshot (US_OPTION),
   save each result to its own file, then `python3 xsp-atm-model/oi_log.py
   build <date> <XSP> <files>`. Commit and push oi-log/oi_<date>.json.
   Report its one-line summary. No email.

## Late fade (3:30 PM, log-only shadow, added 2026-12-31)
1. Market holiday: say so and stop. Half day (1 PM close): skip, say so.
2. Webull XSP snapshot and the full chain, as in Tick step 2.
3. XSP at 10:30: Webull get_stock_bars (US_INDEX, SPX, M5), the bar that
   opens at 10:30 ET, its open / 10. If that fails, use xsp_forward from
   the day's 10:30 quote log row.
4. VIX1D: `venv/bin/python -c "import yfinance as y; print(y.Ticker('^VIX1D').history(period='1d', interval='5m').Close.iloc[-1])"`
   (15 minutes late is fine); if it fails, the latest snapshot's vix1d.
5. `python3 trading-bot/paper_bot.py latefade <date> <HH:MM> <XSP> <XSP_1030> <VIX1D> --chain /tmp/webull_chain.csv`,
   then `dbrows`; write rows as in Tick step 4 (ifVersion for existing
   documents). It trades only when the 10:30-now move is at least config
   latefade min_move_sigma (2.45) 30-minute VIX1D sigmas: the ATM option
   against the move at the ask, 3x sell limit or expiry.
6. Never email, never count it toward the paper account, month stops or
   contract size. Report one line. Judge it at the February review (about
   12 signals): average, win rate, +200% hits, both halves, without the
   best day.

## Close (4:10 PM, or on request after 4:00)
1. Webull XSP close. For every trade, shadow trade and late-fade trade still open, get
   get_option_bars (M1) from its entry time; if a bar's high reached the
   target plus $0.02 (fill rule), close it at the target, timed at that
   bar, before settling the rest: `paper_bot.py hits <bars file> [...]`.
   get_option_bars results are too large to show: they are saved to a
   tool-results file (a JSON list of {symbol, result}). Pass those file
   paths straight to `paper_bot.py hits` and `option-archive/archive.py
   build`. For the scorecard, read the day's earlier snapshot picks from
   git history: `git log --since=<date> -- xsp-atm-model/output/quote_log_row.json`
   and `git show <commit>:portfolio-model/xsp-atm-model/output/quote_log_row.json`.
2. `paper_bot.py settle <date> <close>`, `report`, `dbrows`; write rows
   as in tick step 4.
3. Archive the day: `option-archive/archive.py plan <date> <low> <high>`,
   get_option_bars per batch, `archive.py build`, commit and push to the
   session branch. Catch up any missing day inside Webull's one-week window.
4. Scorecard: for each snapshot today, the model's call and put verdicts,
   edge and chance of +200%, against what each option did in the archive
   (peak multiple, close value), including the side not bought. Verdict:
   right, wrong, or skipped a winner. Apply the side switch rule in
   CLAUDE.md and put its UPSIDE call and put counts in the line. Add the
   late fade result (traded or not, move in sigma, P&L). Save one line under "Scorecard
   lines" in portfolio-model/CLAUDE.md (standing approval), commit, push.
   If a paper trade closed today, email the result (exit, how, P&L,
   month total) to ijafri308@gmail.com and caseanalytica@gmail.com only.
5. Fridays: review the week's lines for patterns; propose any rule test
   (xsp-rule-test standard) or memory note for approval. Never change a
   rule from one day.

After a worker restart, check whether the last bot email was sent
(paper buy or day result). If not, send it marked as late, then carry on.

No em dashes and no exclamation points.
