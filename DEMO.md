# Demo guide

Two recorded videos, 2 to 3 minutes each. Use the points as reminders. Do not read them out.

**Recording tips**
- Record part 1 and part 2 separately. Make two or three takes and keep the best one
- A small mistake is fine. Correct yourself and go on
- If you get stuck, stop, breathe and start that step again. You can cut it later
- If you cut the waiting time of the run, say so: "I cut the waiting time here"

## Part 1: About me (2 to 3 minutes)

**Who I am (20 s)**
- Ali, from Cairo in Egypt
- Graduated in computer science last summer, second in my department
- Now doing my master's, and part-time teaching assistant this term

**What I work on (60 s)**
- I like to try new things: started with desktop apps and games
- Now mostly web apps and automation, with Python and React
- Just finished a DevOps trainee role
- Co-author of an IEEE paper: we trained small language models to write summaries
- First the model learned from examples, then it learned which summaries are better
- After that, the summaries stayed closer to the facts, with fewer invented things
- Check before recording: the paper's abstract says the same

**What I enjoy most (40 s)**
- Four words: **build, compare, improve, happy**
- I build a first version, then I try to make it better and faster
- I compare the runs: is it faster, and is the quality still the same?
- I go on until I like the result
- Example: first a scraper for many stores, then I focused on one store.
  I blocked the images and compared: same products, a third fewer requests

**Bridge to part 2 (10 s)**
- "Next, I will show you something I built: a scraper for a supermarket website"

## Part 2: Screen share (about 3 minutes)

| Time | Step | On screen |
| --- | --- | --- |
| 0:00 | 1. The problem | Shop page in the browser |
| 0:20 | 2. Live run | Terminal |
| 1:00 | 3. Excel result | Excel, sheet "Products" |
| 1:20 | 4. Wrong barcode | `src/main.py` line 721 |
| 1:50 | 5. Two bugs I found | `src/main.py` lines 374 and 42 |
| 2:25 | 6. Deployment | `Dockerfile`, then maybe the Apify run |
| 2:45 | 7. What is next | Terminal with the summary |

### 1. The problem (20 s)

- One product has two pages: Arabic and English
- I want one row: both names, price, barcode, nutrition facts
- The SKU, the shop's product number, is the same on both pages

### 2. Live run (40 s, the run also takes about 35 to 50 s)

```powershell
.venv\Scripts\python -m src
```

Talk while it runs:
- Step 1: it reads two lists of pages, Arabic and English, together about 138,000
- Step 2: it opens the first 10 pages of each list, several at the same time
- Step 3: it matches the Arabic and English page by SKU. 20 pages become 10 products
- Both lists start in the same order. Later they drift apart, so large runs miss a few pairs
- Step 4: it asks Open Food Facts about each barcode
- The summary shows real totals. One price is missing because the product is out of stock

### 3. Excel result (20 s)

```powershell
.venv\Scripts\python export_to_excel.py
```

```powershell
start carrefour_products.xlsx
```

- One row per product, Arabic goes from right to left
- Point at one row: both names, price, barcode, calories
- The broom has no nutrition facts, and that is correct

### 4. The wrong barcode (30 s)

Show `src/main.py` lines 721 to 765.

- This was especially difficult, because nothing crashed. The data was just wrong
- My first version took the first barcode in the page code. It could belong to another product
- A wrong barcode also gives wrong nutrition facts
- Now I find the section with our SKU and read the barcode only there (line 756)
- While preparing this video I made it stricter: no match means an empty field. Empty is better than wrong

Old version, if you want to show it:

```powershell
git show 9a9793d -- src/main.py
```

### 5. Two bugs I found while preparing (35 s)

**Blocking came too late.** Show lines 374 to 378 and line 370.
- I blocked images inside the page handler, but the page was already loaded then
- Now a pre-navigation hook does it before the page opens
- Measured: about 1,410 requests, not 2,140. The time gain is small

**The cache could break.** Show lines 42 to 56.
- `lru_cache` saved the coroutine, and you can await a coroutine only once
- I save the task. You can await a task many times
- It never broke a normal run, but it was a hidden bug

Optional, about 8 seconds:

```powershell
.venv\Scripts\python -m pytest tests -v
```

Say it openly: "I used AI tools to help me find and fix these problems. I checked them with tests and real runs."

### 6. Deployment (20 s)

Show `Dockerfile` line 2.

- It runs on Apify, a cloud platform for scrapers
- The old image had Playwright, but no browser. On my laptop it worked, because the browser was there
- Now I use an image that already has the browser inside. Some config files were broken too
- I tested it with one small cloud run: 10 pages, 5 products, 65 seconds, about 2 US cents
- The shop did not block it. That was only one small run, so I don't know about a large one

Optional: show the finished run in the Apify Console. Do not open Settings, because tokens are there.

### 7. What I would still optimize (15 s)

- Read the page data as real JSON, not with text search
- Pair Arabic and English pages by SKU before opening them. For large runs a few pairs do not match
- Test whether a simple HTTP request is enough, without a browser
- Find out why each page is slower in the cloud than on my laptop

## Checklist before recording

- [ ] At least 5 GB of free disk space for the video file
- [ ] Do one test run about 10 minutes before
- [ ] Close the old Excel file, or the export cannot save the new one
- [ ] Open only: terminal in the project folder, VS Code with `src/main.py` and `Dockerfile`, one shop page
- [ ] Text size: `Ctrl` and `+` in the terminal and in VS Code, until you can read it on a phone
- [ ] Windows: turn on "Do not disturb"
- [ ] Close mail, chat, other browser tabs and other projects
- [ ] No `.env` file, no Apify settings page and no token on screen
- [ ] Clear the terminal with `cls`
- [ ] Water, and a short note with the 7 steps next to the camera

Arabic can look broken in the terminal. That is only the terminal. Show Arabic in Excel.

## Backup plan

If the run fails, stop the recording, wait a few minutes and record again. If it still fails on the last day, show the saved run and say: "This is a run I saved earlier." Do not pretend it is live.

```powershell
Get-Content backup\good_run\log.txt -Encoding utf8
```

```powershell
start backup\good_run\carrefour_products_backup.xlsx
```

The `backup` folder is only on this laptop, not on GitHub.

## Eight likely questions

Nobody asks these during the video. They may come later, in a message or a call.

1. **Why a browser and not simple HTTP requests?**
   I started with a browser because the page uses a lot of JavaScript. The main data is in the HTML, so simple requests may be enough. I have not tested that yet.
2. **How do you know the barcode is right?**
   It must be in the same section as our SKU. For 9 of 10 products, the name in Open Food Facts was checked too, with help from an AI tool. It was the same product.
3. **What happens if the shop changes its website?**
   Some fields will be empty. The summary shows it, for example "price: 0 of 10". It does not send an alert.
4. **How would you run all 138,000 pages?**
   Not like this. At today's speed it would take more than two days. That is an estimate, not a test. I would first try it without a browser and save progress on the way.
5. **Does image blocking make it faster?**
   Only a little: 38.0 seconds on average, against 40.8. It was three runs each and the times overlap. The clear gain is a third fewer requests.
6. **Why does `lru_cache` fail with async?**
   An async function returns a coroutine, not the result. A coroutine works once. A task keeps its result.
7. **Is it allowed to scrape this site?**
   I read public product pages, only 20 in a run, for a demo. For real use I would check the terms and `robots.txt` first, or ask for permission.
8. **How much did AI do?**
   AI tools helped me find and fix problems and write tests. I can explain each change, and I checked the results on the real site.
