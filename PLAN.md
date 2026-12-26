# Plan and progress

Goal: fix this project, run it on the real site, and prepare a short video demo.
Deadline: 28 December 2026. Work happens on the `demo` branch.

**If the work stops, start here:** find the first unticked box and continue from it.
Commit and push after every small step.

## Rules

- No new features, frameworks or big rewrites. Make the smallest fix that works.
- Never invent results. If something failed or was not tested, write that down.
- Never commit tokens or `.env` files. Never name a client or a former employer.
- Pushing to GitHub (`demo` branch) is approved. `apify push` still needs a clear yes first.
- Say openly that AI tools helped to find and fix problems.
- Use simple English. The owner must be able to explain every change.

## Phase 1: Fix

Confirm each problem before fixing it.

- [x] 1. `.actor/actor.json`, `input_schema.json`, `output_schema.json` are valid JSON
      (confirmed broken: a JSON parser rejects all three)
- [x] 2. Dockerfile uses `apify/actor-python-playwright:3.13-1.56.0`
      (confirmed: the tag exists on Docker Hub; the old image was `apify/actor-python:3.11`)
- [x] 3. Keep `apify==2.7.3`, `crawlee==0.6.12`; pin `playwright==1.56.0`,
      `pydantic==2.11.10`, `browserforge==1.2.3`; compare imports before and after
- [x] 4. Move image/style blocking from `product_page_handler` to a Crawlee
      `pre_navigation_hook`, so it is active before the page loads
- [x] 5. Replace `lru_cache` on async functions with a small async cache that stores the task
- [x] 6. Short tests for 4 and 5 with a local fake page. Show them failing on the old
      code and passing on the new code. (`.gitignore` ignores `test_*.py`: add an exception)

## Phase 2: Set up and run

- [x] 1. New `.venv` in this folder (not the old one in the parent folder), install
      requirements and Playwright Chromium
- [ ] 2. Real run: `https://www.carrefourksa.com/sitemap.xml`, limit 20 pages. Check both
      names, price, barcode, nutrition. If the site changed, find the cause first
  - Check: does the page limit pick Arabic and English pages of the *same* products?
  - Check: `extract_barcode` has a fallback that takes *any* barcode on the page.
    That can bring the wrong-barcode bug back
- [ ] 3. Excel export that is easy to read, with Arabic shown correctly
- [ ] 4. Clear log that ends with a short summary of real totals and time
- [ ] 5. Three runs, then image blocking on against off, with measured numbers
- [ ] 6. Save one good run and its Excel file as a backup (local; `*.xlsx` is git-ignored)

## Phase 3: Apify (bonus)

- [ ] 1. `apify info` must show the owner's own account. Any other account: stop
- [ ] 2. Ask before `apify push`, then one 20-page run
- [ ] 3. If the store blocks Apify: no workaround and no paid proxies. Write down what happened

## Phase 4: Clean up

- [ ] README: remove the old 80%, 70%, 50% and 99% claims; use only numbers measured now

## Phase 5: Present

- [ ] 1. `DEMO.md`: speaking points for part 1, timed steps for part 2 with exact commands
      and lines, checklist before recording, backup plan, eight likely questions
- [ ] 2. Ask the owner what they enjoy most in their work and use their own answer
- [ ] 3. Quiz, one question at a time: pre-navigation hook, async cache, SKU merge,
      barcode matching, Dockerfile
- [ ] 4. Review what the owner would say for each part and suggest a simpler version

## Results log

Real results only, newest last.

- Phase 1 check: all three JSON files fail to parse. The Docker tag exists.
- The Apify CLI also rejected `input_schema.json` because `editor` was missing. Fixed.
- Problem 3: with `browserforge` 2.1.0 the import works, but every page fails with
  `FileNotFoundError: browserforge/injectors/data/utils.js...`. With 1.2.3 it works.
  Newer playwright and pydantic were not tested on their own.
- Problem 5: `lru_cache` fails only when a result is reused *later*. Two equal calls inside
  one `asyncio.gather` work. So the bug was hidden and did not break a normal run.
- Tests (fake local shop): 2 of 4 failed before the fixes, 4 of 4 pass now.
- The Docker image was changed but not built or run yet.
