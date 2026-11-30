import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
DATA_FILE = Path(__file__).parent / "data" / "SMSSpamCollection"

print("Downloading the dataset...")

# Download the ZIP and keep it in memory
with urllib.request.urlopen(URL, timeout=60) as response:
    zip_bytes = response.read()

# Take out the one file we need
with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
    content = archive.read("SMSSpamCollection")

line_count = len(content.strip().split(b"\n"))
print("Messages downloaded:", line_count)

if line_count != 5574:
    raise SystemExit("Unexpected message count. Stopping.")

if DATA_FILE.exists():
    print("Data file already exists, so it was not changed.")
else:
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_bytes(content)
    print("Data file saved.")

print("Download check passed!")