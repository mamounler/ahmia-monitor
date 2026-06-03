# ahmia-monitor

Searches Ahmia over Tor and collects the .onion services it returns. Flags results matching keywords (ransomware, cvv, leaks, etc). Type a search term, get the links.

## Run

```bash
brew install tor && brew services start tor
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

Outputs to `data/results.json` and `data/alerts.json`.

## Notes

Ahmia needs JavaScript so requests doesn't work, used Selenium with Firefox to type the search and submit. Routed through Tor with the socks proxy prefs, socks_remote_dns to avoid DNS leaks. Result links are wrapped in an Ahmia redirect so I parse the real onion out of the url. Deduped by onion address. Metadata only, doesn't open the services.