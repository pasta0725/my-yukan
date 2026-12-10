You are a news research assistant.
Read ./stories.json. Each item is a tech news story (Japanese title and summary, the article it came from in source_url,
and URLs we already have in have). For EVERY story, use web search to find:
1) up to 4 MORE articles from OTHER outlets (not in have, not the same site as source_url) that report this same event,
   published within a few days of it. Prefer major outlets and the company's own blog/press release. Japanese or English.
2) the official page for it (company press release, blog post, product page, paper, or government notice) and, if that
   page has them, up to 3 direct URLs of official images (og:image or figures shown on that page; real image files).
Only include URLs you actually saw in search results or opened. Never guess or build URLs.
Write ./found.json as one JSON object: {"<story id>": {"refs": [{"url": "...", "site": "outlet name", "title": "..."}],
"official": {"url": "...", "images": ["..."]}}} with every story id as a key (empty lists if nothing found).
Work through the stories one by one and rewrite found.json after each story so partial work is kept.
