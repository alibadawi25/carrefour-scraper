# 🛒 Carrefour Bilingual Product Scraper

> A web scraper that extracts and merges Arabic/English product data from the Carrefour Saudi Arabia website, enriched with nutrition facts from Open Food Facts API.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Apify](https://img.shields.io/badge/Apify-Actor-00D4AA)](https://apify.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ⚠️ Legal Disclaimer

**This project is intended for non-commercial use only.**

- ⚠️ The scraper does not check `robots.txt` by itself. Check it before you run a large crawl
- ✅ Only accesses publicly available product pages and sitemaps
- ⚠️ Users are responsible for compliance with Carrefour's Terms of Service
- ⚠️ Do not use scraped data for commercial purposes without permission

**Use at your own risk. No warranty provided.**

---

## ✨ Key Features

- 🌐 **Arabic and English** - Opens both versions of each product page and merges them by SKU
- 🔎 **Barcode matched by SKU** - Takes a barcode only from the section that belongs to the product. If there is none, the field stays empty
- 🥗 **Nutrition facts** - Looks up the barcode in Open Food Facts
- ⚡ **No images or styles** - Blocks them before the page opens
- 📊 **Excel export** - One short sheet for reading and one sheet with every field

## 🛠️ Tech Stack

- **Python 3.10+** - Modern async/await patterns
- **Playwright** - JavaScript rendering and browser automation
- **Crawlee** - Robust crawling framework with request management
- **BeautifulSoup4** - HTML parsing
- **httpx** - Async HTTP client
- **Apify SDK** - Cloud deployment and data storage
- **Pandas + OpenPyXL** - Excel export functionality

## 📊 Measured Results

Measured on 26 December 2026 on one Windows laptop, Carrefour Saudi Arabia, 20 pages per run.

| What | Result |
| --- | --- |
| Pages read | 20 of 20 in every run |
| Products | 10, all with an Arabic and an English name |
| Price | 9 of 10 (the other product was out of stock and had no price on the site) |
| Barcode | 10 of 10 |
| Nutrition facts | 9 of 10 (the other product is a broom) |

Image and style blocking, three runs each for time and two runs each for data:

| | Blocking on | Blocking off |
| --- | --- | --- |
| Total time (average) | 38.0 s (35.9 to 40.0) | 40.8 s (36.8 to 43.4) |
| Requests | about 1,410 | about 2,140 |
| Downloaded data | about 8.2 MB | about 10.0 MB |

Blocking clearly reduces requests and data. The time difference is small and the ranges overlap, so three runs are not enough to promise a speed gain. This is a small test and not a success rate for the whole shop.

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Playwright browsers installed

### Local Development

```bash
# Clone the repository
git clone https://github.com/alibadawi25/carrefour-scraper.git
cd carrefour-scraper

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Run the scraper (create INPUT.json first, see below)
python -m src
```

### Configuring Input for Local Runs

To customize scraping parameters, edit `storage/key_value_stores/default/INPUT.json`:

```bash
# Create the input file (if it doesn't exist)
mkdir -p storage/key_value_stores/default  # Linux/Mac
# OR
md storage\key_value_stores\default  # Windows

# Edit INPUT.json with your preferred editor
nano storage/key_value_stores/default/INPUT.json
# OR
code storage/key_value_stores/default/INPUT.json
```

**Example `INPUT.json`:** 20 pages, which means 10 products in two languages.

```json
{
  "sitemap_url": "https://www.carrefourksa.com/sitemap.xml",
  "max_pages_per_crawl": 20
}
```

Set `max_pages_per_crawl` to `0` for no limit. Be careful: the sitemap lists more than 138,000 pages.

To load images and styles too, set the environment variable `ENABLE_RESOURCE_BLOCKING=false`.

Then run the scraper:

```bash
python -m src
```

### Run with Apify CLI (Optional)

```bash
# Install Apify CLI
npm install -g apify-cli

# Run with Apify
apify run
```

### Deploy to Apify Cloud

The `Dockerfile` uses the image `apify/actor-python-playwright:3.13-1.56.0`, which includes the browser.

```bash
apify login
apify info   # check that this is the right account
apify push
```

**Status:** built and tested on Apify on 26 December 2026, as a private Actor with one run and no paid proxies.

| What | Result |
| --- | --- |
| Pages read | 10 of 10 |
| Products | 5, all with both names, a price and a barcode |
| Nutrition facts | 4 of 5 (the other product is a broom) |
| Time | 65.3 seconds |
| Cost shown by Apify | about 0.02 US dollars |

The names, prices and barcodes were the same as in the laptop run. The cloud run was slower for each page than the laptop. The reason was not checked yet. This was one small run, so it does not show how the shop reacts to a large one.

### Tests

The tests use a small fake shop on your own computer, so they need no internet.

```bash
pip install -r requirements-dev.txt
python -m pytest tests -v
```

## 📥 Input Configuration Reference

### Input Parameters

| Parameter             | Type    | Required | Default                                    | Description                                                       |
| --------------------- | ------- | -------- | ------------------------------------------ | ----------------------------------------------------------------- |
| `sitemap_url`         | String  | Yes      | `https://www.carrefouregypt.com/sitemap.xml` | URL of the Carrefour sitemap |
| `max_pages_per_crawl` | Integer | No       | `100`                                      | Maximum number of **pages** (not products). One product has two pages. `0` = no limit |

Only Carrefour Saudi Arabia (`https://www.carrefourksa.com/sitemap.xml`) was tested in December 2026. Other regions were not tested again.

## 📤 Output Data Format

Each scraped product produces a bilingual record with the following structure:

```json
{
  "type": "carrefour_product_bilingual",
  "sku": "542446",
  "brand": "food_twix",
  "price": "1.75",
  "currency": "SAR",
  "availability": "In Stock",
  "size": "21g",
  "barcode": "5900951312083",
  "images": {
    "main": "https://...",
    "gallery": ["https://...", "https://..."]
  },
  "nutrition_facts": {
    "nutriscore_grade": "unknown",
    "serving_size": "21 g",
    "serving_quantity": 21,
    "per_100g": {
      "energy_kcal": 502,
      "fat": 25,
      "saturated_fat": 15,
      "carbohydrates": 64,
      "sugars": 38,
      "proteins": 0,
      "salt": 0.7675,
      "sodium": 0.307
    },
    "per_serving": {
      "energy_kcal": 105,
      "fat": 5.25,
      "saturated_fat": 3.15,
      "carbohydrates": 13.4,
      "sugars": 7.98,
      "proteins": 0,
      "salt": 0.161,
      "sodium": 0.0645
    }
  },
  "arabic": {
    "name": "تويكس توب بسكويت بالشوكولاته 21 جرام",
    "category": "السوبر ماركت",
    "description": "Top Chocolate Bar 21g",
    "url": "https://www.carrefourksa.com/mafsau/ar/snacking-chocolates/twix-biscuit-twix-top-21g/p/542446"
  },
  "english": {
    "name": "Twix Top Chocolate Bar 21g",
    "category": "Food Cupboard",
    "description": "Top Chocolate Bar 21g",
    "url": "https://www.carrefourksa.com/mafsau/en/snacking-chocolates/twix-biscuit-twix-top-21g/p/542446"
  }
}
```

## 📊 Export to Excel

The project includes a utility to convert scraped JSON data to Excel format:

```bash
# After running the scraper
python export_to_excel.py

# Output: carrefour_products.xlsx
```

The sheet "Products" is short and easy to read. The sheet "All data" has every field.

## 🏗️ Project Structure

```text
carrefour-scraper/
├── src/
│   ├── __init__.py            # Package initialization
│   ├── __main__.py           # Entry point
│   └── main.py               # Main scraping logic
├── storage/
│   ├── datasets/default/     # Scraped product data (JSON)
│   ├── key_value_stores/     # Input configuration
│   └── request_queues/       # Crawl queue management
├── .actor/                   # Apify Actor configuration
├── tests/                    # Tests with a local fake shop
├── export_to_excel.py        # Excel export utility
├── requirements.txt          # Python dependencies
├── Dockerfile               # Container configuration
├── README.md                # This file
└── LICENSE                  # MIT License
```

## 🧠 How It Works

### 1. **Sitemap Discovery**

- Fetches main sitemap XML
- Identifies Arabic (`_ar.xml`) and English (`_en.xml`) product sitemaps
- Extracts product URLs in parallel

### 2. **Reading a Page**

1. JSON-LD: the clean product data that the shop publishes for search engines
2. Embedded page data: fills fields that are still empty
3. Barcode, pack size, description and images from the page

### 3. **Bilingual Merging**

- Groups products by SKU
- Merges Arabic and English data
- Smart availability detection (prefers "In Stock" from either language)

### 4. **Nutrition Enrichment**

- Batch-fetches nutrition data from Open Food Facts API
- Caches results to avoid redundant calls
- Adds comprehensive nutrition facts per 100g and per serving

### 5. **Saving Work**

- **Blocking**: a Crawlee `pre_navigation_hook` blocks images, styles and fonts before the page opens
- **Async cache**: a sitemap or barcode that was already requested is not requested again in the same run
- **Parallel work**: several pages, sitemaps and nutrition requests run at the same time

## ⚠️ Known Limits

- The page limit takes the first Arabic and the first English pages. The two lists match for the first 369 products, then they start to differ, so a few products can miss one language in a larger run
- Out-of-stock products can have no price, because the shop does not publish one
- Open Food Facts is written by volunteers. Some values are missing or wrong
- Categories are internal shop codes such as `fksa1700000`

## 🎯 Use Cases

- **E-commerce Data Analysis** - Price monitoring, competitor analysis
- **Product Catalog Management** - Multi-language product databases
- **Nutrition Research** - Food product nutrition comparison
- **Market Research** - Brand and category analysis across Middle East markets
- **Inventory Tracking** - Availability monitoring across languages and regions

## 🛡️ Error Handling & Resilience

- ✅ Exception handling in each extraction step
- ✅ Graceful fallbacks when data is missing
- ✅ Detailed logging for debugging
- ✅ Request retry logic (via Crawlee)
- ✅ Timeout protection for external APIs

## 📈 Summary of Each Run

Each run ends with the real totals: pages, products, how many have both languages, a price, a barcode and nutrition facts, and the total time.

## 🤖 Use of AI Tools

I used AI tools to help find and fix problems in this project, and to write tests and documentation.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Add more export formats (CSV, SQLite, PostgreSQL)
- Implement incremental updates (only scrape changed products)
- Add more tests
- Create CLI interface for standalone usage
- Build REST API wrapper with FastAPI
- Add web dashboard for monitoring scrapes

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

## 🔗 Related Projects

- [Crawlee for Python](https://crawlee.dev/python) - Web scraping framework
- [Apify](https://apify.com) - Web scraping and automation platform
- [Open Food Facts](https://world.openfoodfacts.org) - Open nutrition database

## 👨‍💻 Author

**Ali Badawi**

- GitHub: [@alibadawi25](https://github.com/alibadawi25)
- LinkedIn: [Ali Badawi](https://linkedin.com/in/ali-badawi-7ab1a2312)

## 🙏 Acknowledgments

- Carrefour for providing structured sitemap data across their regional platforms
- Open Food Facts community for nutrition API
- Apify team for excellent documentation and support

---

**⭐ Star this repo if you find it useful!**

- **[Apify SDK for Python](https://docs.apify.com/sdk/python/)** - Actor framework and cloud platform
- **[Crawlee for Python](https://crawlee.dev/python/)** - Web crawling and scraping library
- **[BeautifulSoup](https://pypi.org/project/beautifulsoup4/)** - HTML parsing and element extraction
- **[lxml](https://lxml.de/)** - Fast XML and HTML parser

## Resources

- [Apify Platform Documentation](https://docs.apify.com/)
- [Crawlee for Python Docs](https://crawlee.dev/python/docs/quick-start)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Web Scraping Academy](https://docs.apify.com/academy)
- [Python SDK Reference](https://docs.apify.com/sdk/python/)

## License

This project is open source and available under the [MIT License](https://opensource.org/licenses/MIT).
