"""Turn the last run into an Excel file.

Run with:  .venv\\Scripts\\python export_to_excel.py

Sheet "Products" is short and made for reading on screen.
Sheet "All data" has every field.
"""

import json
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DATASET_DIR = Path('storage/datasets/default')
OUTPUT_FILE = 'carrefour_products.xlsx'

NUTRIENTS = {
    'energy_kcal': 'Energy', 'fat': 'Fat', 'saturated_fat': 'Saturated_Fat',
    'carbohydrates': 'Carbs', 'sugars': 'Sugars', 'fiber': 'Fiber',
    'proteins': 'Protein', 'salt': 'Salt', 'sodium': 'Sodium',
}

# Column name -> width on the "Products" sheet
READABLE_COLUMNS = {
    'SKU': 11, 'English name': 44, 'Arabic name': 40, 'Price': 9,
    'Currency': 10, 'Stock': 13, 'Barcode': 17, 'Nutri-Score': 12,
    'kcal / 100g': 12, 'Sugar / 100g': 13, 'Protein / 100g': 15,
}


def load_products() -> list[dict]:
    """Read all products of the last run, sorted by SKU."""
    files = [f for f in DATASET_DIR.glob('*.json') if not f.name.startswith('__')]
    products = [json.loads(f.read_text(encoding='utf-8')) for f in files]
    return sorted(products, key=lambda p: p['sku'])


def number(value):
    """Turn '9.99' into 9.99 so Excel can sort it. Keep empty as empty."""
    return float(value) if value not in ('', None) else None


def readable_row(product: dict) -> dict:
    """One short row for the "Products" sheet."""
    nutrition = product['nutrition_facts']
    per_100g = nutrition.get('per_100g', {})
    grade = nutrition.get('nutriscore_grade') or ''
    return {
        'SKU': product['sku'],
        'English name': product['english']['name'],
        'Arabic name': product['arabic']['name'],
        'Price': number(product['price']),
        'Currency': product['currency'],
        'Stock': product['availability'],
        'Barcode': product['barcode'],
        'Nutri-Score': grade.upper() if len(grade) == 1 else '',
        'kcal / 100g': per_100g.get('energy_kcal'),
        'Sugar / 100g': per_100g.get('sugars'),
        'Protein / 100g': per_100g.get('proteins'),
    }


def full_row(product: dict) -> dict:
    """One row with every field for the "All data" sheet."""
    row = {
        'SKU': product['sku'],
        'Brand': product['brand'],
        'Price': number(product['price']),
        'Currency': product['currency'],
        'Availability': product['availability'],
        'Size': product['size'],
        'Barcode': product['barcode'],
    }
    for language in ('arabic', 'english'):
        for field in ('name', 'category', 'description', 'url'):
            title = 'URL' if field == 'url' else field.capitalize()
            row[f'{language.capitalize()}_{title}'] = product[language][field]
    row['Main_Image'] = product['images']['main']
    row['Gallery_Images'] = ', '.join(product['images']['gallery'])

    nutrition = product['nutrition_facts']
    row['Nutriscore'] = nutrition.get('nutriscore_grade')
    row['Serving_Size'] = nutrition.get('serving_size')
    for group, suffix in (('per_100g', '100g'), ('per_serving', 'Serving')):
        for key, title in NUTRIENTS.items():
            row[f'{title}_{suffix}'] = nutrition.get(group, {}).get(key)
    return row


def format_sheet(sheet, widths: dict | None = None) -> None:
    """Dark header, frozen first row, filters, and right-to-left Arabic."""
    sheet.freeze_panes = 'A2'
    sheet.auto_filter.ref = sheet.dimensions
    for index, header in enumerate(sheet[1], 1):
        header.font = Font(bold=True, color='FFFFFF', size=12)
        header.fill = PatternFill('solid', fgColor='1F4E78')
        header.alignment = Alignment(horizontal='center', vertical='center')
        column = get_column_letter(index)
        sheet.column_dimensions[column].width = (widths or {}).get(header.value, 18)

        is_arabic = 'Arabic' in header.value and 'URL' not in header.value
        for cell in sheet[column][1:]:
            cell.font = Font(size=12)
            if is_arabic:
                # readingOrder=2 means right-to-left
                cell.alignment = Alignment(horizontal='right', readingOrder=2)
            if header.value == 'Price':
                cell.number_format = '0.00'


def main() -> None:
    products = load_products()
    if not products:
        print('No products found. Run the scraper first: python -m src')
        return

    with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
        pd.DataFrame([readable_row(p) for p in products]).to_excel(
            writer, sheet_name='Products', index=False
        )
        pd.DataFrame([full_row(p) for p in products]).to_excel(
            writer, sheet_name='All data', index=False
        )
        format_sheet(writer.sheets['Products'], READABLE_COLUMNS)
        format_sheet(writer.sheets['All data'])
        writer.sheets['Products'].sheet_view.zoomScale = 120

    print(f'Exported {len(products)} products to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
