# KeyONE Web (`keyone-web`)

Statický vícejazyčný web **KeyONE / KeyONE Studio** publikovaný přes GitHub Pages (`CNAME`, `.nojekyll`).

## Struktura a jazykové mutace

- **8 jazykových mutací:** `cs/`, `de/`, `en/`, `es/`, `fr/`, `ja/`, `pl/`, `pt/`
- **Sdílené soubory a assety:** `index.html`, `styles.css`, `studio-links.js`, `robots.txt`, `sitemap.xml`
- **Brand a promo podklady:** `keyone-emblem.webp`, `keyone-studio-emblem.jpg`, `keyone-studio-icon.png`, `keyone-studio-wordmark.jpg`, `keyone-wordmark-blue.svg`, `keyone-wordmark.webp`, promo média pro **PhotosFinder 1.0.2** (`photosfinder-icon.png`, `photosfinder-promo.mp4`, `photosfinder-teaser-2026.*`) a zmínky produktu **DOX Finance**.
- **Větve:** `main`, `legal/unified-terms-v1-review` (celkem 58 souborů)

## Využití v DOX ekosystému

Centrální **vícejazyčný rozcestník, brand assety a distribuční šablona** pro webovou prezentaci produktů KeyONE a DOX.


## Aktuální schválená značka a produktový katalog

Hlavička a patička používají modrý horizontální wordmark ze schválených assetů
KeyONE Studio v PhotosFinderu (zdroj 960 × 400). Čtvercový favicon je zmenšenina
celého schváleného čtvercového loga, bez ořezu. Všechny nové PNG mají před
publikováním odstraněná popisná metadata; obrazová data a barevné chunky jsou
nezměněné. Ověření: `python3 tests/validate_portfolio.py`.

Katalog odděluje webovou verzi PhotosFinderu od čekající kontroly v Mac App Storu,
DOX DOCK od dosud nezahájeného prodeje a vývojové projekty bez nákupních odkazů.
