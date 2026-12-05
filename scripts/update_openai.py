import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SOURCE = "https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps"
TARGET = Path("openai.txt")
DOMAIN = re.compile(r"(?:\*\.)?(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", re.I)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Unexpected redirect")

class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.tag = None
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag in ("p", "li", "h1", "h2", "h3", "h4", "h5", "h6"):
            if self.tag is None:
                self.tag = tag
                self.parts = []
    def handle_data(self, data):
        if self.tag:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == self.tag:
            self.blocks.append((tag, "".join(self.parts).strip()))
            self.tag = None

def main():
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 (OpenAI allowlist updater)"})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
        if response.status != 200 or response.headers.get_content_type() != "text/html":
            raise ValueError("Unexpected response")
        raw = response.read(4000001)
        if len(raw) > 4000000:
            raise ValueError("Response too large")
    parser = Parser()
    parser.feed(raw.decode("utf-8"))
    # Accept only a contiguous run of standalone domain entries after
    # an explicit allowlist/domain heading or introductory paragraph.
    candidates = []
    armed = False
    run = []
    for tag, value in parser.blocks:
        if DOMAIN.fullmatch(value):
            if armed:
                run.append(value.lower())
            continue
        if run:
            candidates.append(run)
            run = []
            armed = False
        if tag.startswith("h") or tag == "p":
            armed = bool(re.search(r"allow.?list|whitelist|domains? (?:to|that|should|used|need)|following domains", value, re.I))
    if run:
        candidates.append(run)
    candidates = [r for r in candidates if len(r) >= 15]
    if len(candidates) != 1:
        raise ValueError("Could not identify one unambiguous domain list")
    domains = set(candidates[0])
    if not {"*.openai.com", "*.chatgpt.com", "*.oaistatic.com"} <= domains:
        raise ValueError("Required source anchors missing")
    if any(len(d) > 253 for d in domains):
        raise ValueError("Domain too long")
    rules = {("@@||" + d[2:] + "^") if d.startswith("*.") else d for d in domains}
    previous = {line for line in TARGET.read_text().splitlines() if line and not line.startswith("#")}
    if len(rules ^ previous) > max(3, len(previous) // 5):
        raise ValueError("Large change requires manual review")
    output = "# Source: " + SOURCE + "\n# Pi-hole v6 subscribed allowlist\n" + "\n".join(sorted(rules)) + "\n"
    TARGET.write_text(output, encoding="utf-8")

if __name__ == "__main__":
    main()
