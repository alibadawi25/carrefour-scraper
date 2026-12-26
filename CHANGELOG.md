# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-26

### Fixed

- Three Actor config files were not valid JSON
- The Docker image had no browser
- `playwright`, `pydantic` and `browserforge` are pinned, because a newer `browserforge` breaks crawlee 0.6.12
- Images and styles are now blocked before the page opens, not after
- `lru_cache` on async functions is replaced by a small async cache
- A product name with "&" was replaced by "Pack Size"
- A barcode is never taken from another product

### Changed

- Shorter log with a summary, easier Excel file, tests with a local fake shop
- Old performance numbers were removed. See the README for measured numbers

## [1.0.0] - 2026-03-02

### ✨ Added

- Bilingual product data extraction (Arabic & English)
- SKU-based product merging across languages
- Open Food Facts API integration for nutrition data
- Multi-phase extraction strategy (JSON → JSON-LD → DOM → Button clicks)
- Excel export utility (`export_to_excel.py`)
- LRU caching for sitemap and nutrition API calls
- Parallel sitemap fetching for both languages
- Batch nutrition fact fetching
- Resource blocking (images, CSS, fonts) for faster scraping
- Comprehensive performance metrics and logging
- Smart availability detection across languages
- Docker support for containerized deployment
- Apify Actor configuration for cloud deployment

### 📝 Documentation

- Comprehensive README with usage examples
- MIT License
- Contributing guidelines
- Setup instructions for local development
- Example input/output formats

### 🛠️ Technical

- Python 3.10+ with async/await
- Playwright for JavaScript rendering
- Crawlee framework for robust crawling
- BeautifulSoup4 for HTML parsing
- httpx for async HTTP requests
- Pandas + OpenPyXL for Excel export

---

## [Unreleased]

### Planned Features

- [ ] CLI interface for standalone usage
- [ ] REST API wrapper with FastAPI
- [ ] CSV export option
- [ ] SQLite/PostgreSQL storage backend
- [ ] Incremental scraping (only changed products)
- [ ] Web dashboard for monitoring
- [ ] Price history tracking
- [ ] Product comparison features
- [ ] Email notifications for availability changes

---

## Version History

- **1.1.0** (2026-12-26) - Fixes, tests and measured numbers
- **1.0.0** (2026-03-02) - Initial release with full bilingual support

---

**Note**: This changelog documents major changes. For detailed commit history, see [GitHub commits](https://github.com/alibadawi25/carrefour-scraper/commits).
