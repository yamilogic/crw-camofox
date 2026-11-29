import csv
import json
import sys
import time
from hermes_tools import browser_exec

def fetch_page(url, session_name):
    try:
        # Navigate to the URL
        browser_exec(code=f"""
goto_url('{url}')
wait_for_load()
# Wait a bit for JS to load
import time
time.sleep(5)
# Get the page text
text = js('document.body.innerText')
""", session=session_name)
        # The above code doesn't return the text, we need to capture it.
        # Let's adjust: we'll use the browser_exec to return the text.
        # We'll change the code to print the text and then capture it from stdout.
        # Actually, browser_exec returns the output of the code.
        # We'll do:
        result = browser_exec(code=f"""
goto_url('{url}')
wait_for_load()
import time
import utils.transport
import utils.session
time.sleep(5)
text = js('document.body.innerText')
print('TEXT_START' + text + 'TEXT_END')
""", session=session_name)
        output = result['output']
        # Extract text between TEXT_START and TEXT_END
        start = output.find('TEXT_START')
        end = output.find('TEXT_END')
        if start != -1 and end != -1:
            text = output[start+len('TEXT_END'):end]
        else:
            text = ''
        return text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return ''

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 fetch_with_browser.py <input_csv> <output_json>")
        sys.exit(1)
    input_csv = sys.argv[1]
    output_json = sys.argv[2]
    
    rows = []
    with open(input_csv, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) >= 2 and row[1].startswith('http'):
                rows.append((row[0], row[1]))
    
    results = []
    for name, url in rows:
        print(f"Fetching {name}...")
        text = fetch_page(url, f"session_{name}")
        md_chars = len(text)
        ok = md_chars >= 800
        results.append({
            "name": name,
            "url": url,
            "md_chars": md_chars,
            "ok": ok
        })
        print(f"  {name}: {md_chars} chars, ok={ok}")
        # Be polite, wait a bit between requests
        time.sleep(2)
    
    with open(output_json, 'w') as f:
        json.dump(results, f, indent=2)
    
    ok_count = sum(1 for r in results if r['ok'])
    print(f"Scraped {len(results)} companies, good pages: {ok_count}")

if __name__ == '__main__':
    main()
