import urllib.request
from pathlib import Path

URL = "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson" # must serve raw JSON, e.g. raw.githubusercontent.com/...
out = Path("data/india_states.geojson")

urllib.request.urlretrieve(URL, out)
print(out, out.stat().st_size, "bytes")
print(out.read_text(encoding="utf-8")[:80])