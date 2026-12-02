"""Cache public research sources without replacing existing downloads."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def fetch(item):
    destination = (ROOT / item['destination']).resolve()
    if not destination.is_relative_to(ROOT) or not item['url'].startswith('https://'):
        raise ValueError('Use HTTPS sources and project-local cache destinations.')
    record = dict(item, attempted_at_utc=datetime.now(timezone.utc).isoformat())
    if destination.is_file():
        record.update(status='cached', bytes=destination.stat().st_size, sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
        return record
    try:
        request = urllib.request.Request(item['url'], headers={'User-Agent': 'Mozilla/5.0 (compatible; scientific-source-review)'})
        with urllib.request.urlopen(request, timeout=45) as response:
            data = response.read(60 * 1024 * 1024 + 1)
            if len(data) > 60 * 1024 * 1024:
                raise ValueError('Source exceeds the 60 MiB download limit.')
            record.update(final_url=response.url, content_type=response.headers.get('Content-Type'), http_status=response.status)
        # A successful HTTP response can still be a download challenge or error page.
        # Keep that response as evidence, but never label it a usable figure or ZIP.
        prefix = data[:5000].lower()
        blocked = any(term in prefix for term in (b'pow_challenge', b'recaptcha',
                                                  b'checking your browser'))
        invalid_type = (destination.suffix == '.zip' and not data.startswith(b'PK')) or (
            destination.suffix == '.pdf' and not data.startswith(b'%PDF'))
        if blocked or invalid_type:
            evidence = destination.with_suffix(destination.suffix + '.response.html')
            evidence.parent.mkdir(parents=True, exist_ok=True)
            if not evidence.exists():
                evidence.write_bytes(data)
            record.update(status='blocked_response', evidence_path=evidence.relative_to(ROOT).as_posix(),
                          error='Response is an access/download challenge or not the requested binary format.')
            return record
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(data)
        record.update(status='downloaded', bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    except Exception as error:
        record.update(status='unavailable', error=f'{type(error).__name__}: {error}')
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding='utf-8'))
    ledger = ROOT / 'data/metadata/wt_image_sources.json'
    prior = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else {'assets': []}
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, plan))
    prior['assets'].extend(records)
    ledger.write_text(json.dumps(prior, indent=2), encoding='utf-8')
    for record in records:
        print(record['id'], record['status'], record.get('bytes', record.get('error')), flush=True)


if __name__ == '__main__':
    main()
