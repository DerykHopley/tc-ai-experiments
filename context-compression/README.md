# Context compression for Claude Code (condense vs no compression)

Does a proxy that compresses Claude Code's context save money, or stretch a subscription's 5-hour limit? Two Claude Code threads got the same six requests, word for word, building a 3D cube theme for a small Astro site. One went through [condense](https://condense.chat), a hosted proxy that compresses each request before it reaches Anthropic. The other went through SafeAgents, a local proxy that doesn't compress. Both used Opus 5.5 at high effort.

## What turned up

In a clean retest, condense saved nothing.

| Retest, all six rounds | condense | No compression |
| --- | --- | --- |
| Cost at API prices | $27.19 | $27.66 |
| 5-hour window used | 15 points | 15 points |
| Weekly limit used | 2 points | 2 points |
| Time to finish | 84 min | 67 min |
| Model calls | 317 | 310 |
| Output tokens | 434k | 350k |
| Look-up commands | 89 | 48 |
| Automatic compactions | 0 | 2 |

- **No saving on the subscription.** Both sides used the same share of the 5-hour window and of the week. The two sides ran one after the other on the same account, starting from a fresh window.
- **No saving at API prices.** The totals were within 2%. condense read 16% fewer tokens from cache ($10.65 against $12.62), then gave that back in output ($8.68 against $6.99).
- **It shrinks each request, not the task.** The condense agent ran almost twice as many look-up commands (file reads, greps, listings) for the same work, and wrote a quarter more output. That fits an agent fetching again what compression took out of its context. It also took a quarter longer.
- **Claude Code already compacts for free.** The uncompressed session compacted itself twice, each time near 370,000 tokens. The condense session never grew large enough to.
- **condense changes the cache lifetime.** 81% of its cache writes used the 5-minute lifetime, against none on the direct side, which used 1 hour throughout. They are cheaper per write but expire after 5 quiet minutes.
- **Its dashboard reports a saving the side-by-side test didn't find.** It compares each request with the same request uncompressed, and claimed $30.22 saved on this run. It cannot see the extra calls and output that follow. With an API key, condense charges 15% of that claimed saving ($4.53), which would make it about 15% dearer than going direct: $31.72 against $27.66.
- **One pair of runs can't settle a small gap.** An earlier run, under messier conditions, had condense costing $28.53 against $18.42. The same direct setup then cost $27.66 in the retest, a swing as big as that whole gap. The retest rules out a large saving, not a small difference either way.
- **An offline replay agreed.** 2,286 recorded turns from a different project, replayed through another compressor (headroom), used 6.7% fewer tokens but cost 6.9% more, because rewriting history broke the prompt cache.
- **A trajectory model was only a pointer.** LangChain's Raven-1 scored each round on six yes-or-no questions. It rated condense higher on "forgot something learned earlier" (0.46 against 0.26 on average). A hand check of its answers on 20 other sessions found its "no" answers reliable and most of its "yes" answers wrong, so this is a lead, not a finding.

**Caveats:** one task, one model and one clean pair of runs. Cost is Anthropic's API list price applied to subscription usage, so it measures the work done, not a bill.

## See the results

**[Report](https://derykhopley.github.io/tc-ai-experiments/context-compression/output/report.html)**: both runs side by side, per round, with the context each call carried, where the money went, the 5-hour window readings, condense's own figures against the transcripts, the Raven-1 scores and the headroom replay. Switch between the retest and the first run, and between cost, calls, look-ups, output and time. A [year calculator](https://derykhopley.github.io/tc-ai-experiments/context-compression/output/calculator.html), also on its own page, scales one unit of work (all six rounds) to a year, as cost for a CFO or output for a CTO, on an API key or a subscription. As measured, condense either ties (when the weekly cap limits both sides) or finishes about 20% less (when time does), because it used the same share of the limits per unit and took a quarter longer.

## How it was measured

- **The requests** are in [prompts.md](prompts.md): one long brief, then five short follow-ups, each sent only after the previous round finished. In the retest the rounds were queued, so neither side sat idle.
- **Tokens and cost** come from each model call's own usage in the Claude Code session transcripts. Prices are Opus 5.5 API rates, by the cache lifetime each call used: input $4/M, cache read $0.20/M, 5-minute cache write $5/M, 1-hour cache write $8/M, output $20/M.
- **The 5-hour window** was read with `/usage` on the same account before and after each side ([data/usage-retest.txt](data/usage-retest.txt), [data/usage-first-run.txt](data/usage-first-run.txt)). It gives whole percents, so each reading is ±1.
- **condense's own figures** were read with its CLI (`dense info`) before and after its retest side.
- **What the first run got wrong:** the condense side changed account between rounds 4 and 5 and rebuilt its cache; the direct side sat idle for over an hour between two rounds; and the two agents chose different browser tools. The retest fixed all three.

## How to rerun

For a new condense version, run the same six rounds again. On a subscription this costs no extra money, only about 2.5 hours per pair of runs.

1. **Start point.** Two fresh worktrees of the site from the same commit as before (`c57ee70`, see [rerun/requests.md](rerun/requests.md)), one per side.
2. **Route only the test thread through condense.** Its default install also routes your shell, editors and desktop app, which mixes other work into its own figures.
3. **Same settings both sides:** Opus 5.5, high effort, the same account. Run the two sides one after the other in the same 5-hour window.
4. **Send the rounds** from [rerun/](rerun/) (`round1.txt` to `round6.txt`), word for word, queuing each so it starts when the previous one ends.
5. **Read usage** before and after each side with `rerun/usage.sh "<side> before"` and `"<side> after"`. Read condense's own figures (`dense info`) before and after its side.
6. **Rebuild the data:** add the new runs' worktree names to the run list at the top of `scripts/build_data.py`, run it on the transcripts, then `npm run build`.

To tell a real gap from noise, run each side twice: the first run and the retest differed by about as much as the gap between the sides.

## Rebuild the page

Node 20 or later.

```sh
cd context-compression
npm install
npm run build      # data/*.json -> output/report.html and output/calculator.html, with d3 and the data inlined
```

The page is built from the saved results in `data/`, so no transcripts or API keys are needed. `scripts/build_data.py` shows how those files were made from the session transcripts, and rebuilds them for anyone who has the transcripts (Python 3, standard library only).

## Files

| File | What's in it |
| --- | --- |
| `data/rounds.json` | Per run, round and side: calls, look-ups, context, output, cache writes, minutes and cost, split into reads, writes and output. |
| `data/calls.json` | Every main-thread model call with the context it carried. |
| `data/window.json`, `data/usage-*.txt` | The `/usage` readings and the window points worked out from them. |
| `data/compactions.json` | Claude Code's automatic compactions. |
| `data/claim.json` | condense's own figures for the retest. |
| `data/raven.json` | Raven-1's score for each question, round and side. |
| `data/replay.json` | The headroom replay, by turn size. |
| `scripts/build_data.py` | Builds the data files from the transcripts. |
| `static/report-template.html`, `static/calculator-template.html`, `render.mjs` | The two page templates and the script that inlines d3 and the data into each. |
| `prompts.md` | The six requests, word for word. |
| `rerun/` | The rerun kit: the six round files, the run setup (`requests.md`) and `usage.sh`. |

The data is from my own Claude Code sessions. The site the agents built is my own.
