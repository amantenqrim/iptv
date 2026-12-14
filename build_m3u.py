import json
import urllib.request

SOURCE_REPO = "yaskar661-lgtm/turkiye-spor"
SOURCE_PATH = "androstream"
BRANCH = "main"
OUTPUT_FILE = "liste.m3u"

HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def get_m3u8_files() -> list[tuple[str, str]]:
    api_url = f"https://api.github.com/repos/{SOURCE_REPO}/contents/{SOURCE_PATH}?ref={BRANCH}"
    items = json.loads(fetch_text(api_url))
    files = []
    for item in items:
        if item.get("type") == "file" and item.get("name", "").endswith(".m3u8"):
            raw_url = item.get("download_url")
            if raw_url:
                files.append((item["name"], raw_url))
    return files

def extract_stream_url(m3u8_content: str) -> str | None:
    for line in m3u8_content.splitlines():
        line = line.strip()
        if line.startswith("http://") or line.startswith("https://"):
            return line
    return None

def main() -> None:
    files = get_m3u8_files()
    lines = ["#EXTM3U"]
    for filename, raw_url in files:
        try:
            content = fetch_text(raw_url)
            stream_url = extract_stream_url(content)
            if stream_url:
                channel_name = filename.removesuffix(".m3u8")
                lines.append(f"#EXTINF:-1,{channel_name}")
                lines.append(stream_url)
        except Exception as exc:
            print(f"Atlandı ({filename}): {exc}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
