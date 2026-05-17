"""One-command lead finder. Usage: python find_leads.py [source] "<query>" "<location>" """
import argparse
import asyncio
import re
import sys
from pathlib import Path

from py_lead_generation import GoogleMapsEngine, YelpEngine
from py_lead_generation.src.engines.playwright_config import PlaywrightEngineConfig

SOURCES = {'gmaps': GoogleMapsEngine, 'yelp': YelpEngine, 'both': None}


def slugify(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_') or 'leads'


async def run_one(source: str, query: str, location: str, zoom: float, headless: bool, out_dir: Path) -> Path:
    if headless:
        PlaywrightEngineConfig.BROWSER_PARAMS = {'headless': True, 'proxy': None, 'slow_mo': 0}

    if source == 'gmaps':
        engine = GoogleMapsEngine(query, location, zoom)
    elif source == 'yelp':
        engine = YelpEngine(query, location)
    else:
        raise ValueError(f'Unknown source: {source}')

    print(f'[{source}] Searching "{query}" in "{location}"...', flush=True)
    await engine.run()

    filename = out_dir / f'{source}_{slugify(query)}_{slugify(location)}.csv'
    out_dir.mkdir(parents=True, exist_ok=True)
    engine.save_to_csv(str(filename))
    print(f'[{source}] Saved {len(engine.entries)} leads -> {filename}', flush=True)
    return filename


async def main() -> int:
    p = argparse.ArgumentParser(description='Find business leads from Google Maps and/or Yelp.')
    p.add_argument('query', nargs='?', help='What to search for, e.g. "dentists"')
    p.add_argument('location', nargs='?', help='Where to search, e.g. "Brooklyn NY"')
    p.add_argument('--source', choices=list(SOURCES), default='both', help='Lead source (default: both)')
    p.add_argument('--zoom', type=float, default=12, help='Google Maps zoom (default: 12)')
    p.add_argument('--show-browser', action='store_true', help='Show the browser window (default: headless)')
    p.add_argument('--out', default='./leads', help='Output directory (default: ./leads)')
    args = p.parse_args()

    query = args.query or input('Search query (e.g. "barbershop"): ').strip() or 'barbershop'
    location = args.location or input('Location (e.g. "Paris"): ').strip() or 'Paris'
    out_dir = Path(args.out)

    sources = ['gmaps', 'yelp'] if args.source == 'both' else [args.source]
    results = []
    for src in sources:
        try:
            results.append(await run_one(src, query, location, args.zoom, not args.show_browser, out_dir))
        except Exception as e:
            print(f'[{src}] FAILED: {e}', file=sys.stderr)

    if results:
        print('\nDone. Files:')
        for r in results:
            print(f'  {r}')
        return 0
    return 1


if __name__ == '__main__':
    raise SystemExit(asyncio.run(main()))
