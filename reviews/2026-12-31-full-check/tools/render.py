"""Render a README as PyPI does and say what stands in the result: its headings, code blocks, tables, links, and Markdown that was left."""
import re, sys
from readme_renderer import markdown
text = open(sys.argv[1], encoding="utf-8").read()
html = markdown.render(text)
if html is None: sys.exit("not rendered")
open(sys.argv[2], "w", encoding="utf-8").write(html)
tags = re.findall(r"<(h[1-6]|pre|table|li|a|img|p)\b", html)
print({t: tags.count(t) for t in sorted(set(tags))})
print("headings:", [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h[1-6][^>]*>.*?</h[1-6]>", html, re.S)])
plain = re.sub(r"<pre.*?</pre>|<code.*?</code>", "", html, flags=re.S)
plain = re.sub(r"<[^>]+>", "", plain)
left = [l.strip()[:120] for l in plain.split("\n") if re.search(r"\*\*|`|^\s*[-*#] |\]\(", l)]
print("Markdown left:", left or "none")
