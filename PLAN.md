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
- [x] 2. Real run: `https://www.carrefourksa.com/sitemap.xml`, limit 20 pages. Check both
      names, price, barcode, nutrition. If the site changed, find the cause first
  - Check: does the page limit pick Arabic and English pages of the *same* products?
  - Check: `extract_barcode` has a fallback that takes *any* barcode on the page.
    That can bring the wrong-barcode bug back
- [x] 3. Excel export that is easy to read, with Arabic shown correctly
- [x] 4. Clear log that ends with a short summary of real totals and time
- [x] 5. Three runs, then image blocking on against off, with measured numbers
- [x] 6. Save one good run and its Excel file as a backup (local; `*.xlsx` is git-ignored)

## Phase 3: Apify (bonus)

- [x] 1. `apify info` shows the owner's own account (checked again after a new sign-in)
- [x] 2. Ask before `apify push`, then one 20-page run (changed to 10 pages by the owner)
- [x] 3. Not needed, the store did not block the run. If the store blocks Apify: no workaround and no paid proxies. Write down what happened

## Phase 4: Clean up

- [x] README: remove the old 80%, 70%, 50% and 99% claims; use only numbers measured now

## Phase 5: Present

- [x] 1. `DEMO.md`: speaking points for part 1, timed steps for part 2 with exact commands
      and lines, checklist before recording, backup plan, eight likely questions
- [x] 2. Ask the owner what they enjoy most in their work and use their own answer
- [ ] 3. Quiz, one question at a time: pre-navigation hook, async cache, SKU merge,
      barcode matching, Dockerfile
      - First round done for all five. Repeat the async cache and the Dockerfile once
        without help (library is not the browser), then tick this box
- [x] 4. Review what the owner would say for each part and suggest a simpler version
      - Part 1 was reviewed point by point. Part 2 is a full draft; the owner still has to
        practise it in their own words
- [ ] 5. Record both videos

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
- Real site, 20 pages: 20 of 20 pages read in every run, 10 products, both names 10/10,
  price 9/10 (one product is out of stock and has no price on the site), barcode 10/10,
  nutrition 9/10 (the other one is a broom).
- For the 9 products Open Food Facts knows, its product name matched the shop's product.
- Found and fixed on the real site: a name with "&" became "Pack Size"; a barcode could
  still come from another product (fallback, and a search window that was too wide).
- Time, three runs each: blocking on 40.0 / 35.9 / 38.1 s, off 36.8 / 43.4 / 42.3 s.
- Data, two runs each: on 8.3 / 8.0 MB and 1407 / 1411 requests, off 10.1 / 9.8 MB and
  2168 / 2118 requests.
- The page limit pairs Arabic and English correctly up to position 369 of the sitemap.
  In the first 1000, 992 products have both languages. Not fixed, listed as a known limit.
- A plain headless Playwright browser was refused by the shop; Crawlee's default browser
  settings worked.
- The Docker image was not built: the laptop had only 12 GB of free disk space.
- `dataset_schema.json` was valid JSON but not in Apify's format. Fixed before the first upload.
- Apify: the image was built without errors (first real test of the Dockerfile). One private
  run without paid proxies: 10 of 10 pages, 5 products, both names 5/5, price 5/5,
  barcode 5/5, nutrition 4/5, 65.3 s, about 0.02 US dollars, 4096 MB memory. Names, prices
  and barcodes are equal to the laptop run. Slower per page than the laptop, reason not checked.
- 29 December: tests 6 of 6 pass; a new real run gave the same totals in 46.0 s.
