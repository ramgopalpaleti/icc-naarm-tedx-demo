"""List image URLs on an ICAR-NAARM page (read-only).

Usage: python tools/list_naarm_images.py [page_url]
"""
import re
import sys
import urllib.parse
import urllib.request

url = sys.argv[1] if len(sys.argv) > 1 else "https://naarm.org.in/home/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 TEDxICARNAARM-site"})
html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
found = []
for m in re.finditer(r"""(?:src|data-src|href)=["']([^"']+\.(?:jpe?g|png|webp))["']|url\(["']?([^"')]+\.(?:jpe?g|png|webp))""", html, re.I):
    u = urllib.parse.urljoin(url, m.group(1) or m.group(2))
    if u not in found:
        found.append(u)
for u in found:
    print(u)
print(f"{len(found)} images on {url}")
links = sorted(set(urllib.parse.urljoin(url, h) for h in re.findall(r'href=["\']([^"\'#]+)["\']', html)
                   if re.search(r"gallery|photo|campus|about|infrastructure", h, re.I)))
print("pages that may hold photos:")
for l in links[:20]:
    print("  ", l)
