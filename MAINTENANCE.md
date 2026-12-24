# Renew India content and calculator maintenance

Buildless static site. Vehicle data lives in `vehicle-catalogue.json`; all prices are INR. `priceMin` drives the budget ceiling and default on-road input. Price notes must disclose included incentives, battery-rental plans and geography. Do not remove those notes when updating prices.

Rebuild in this order:

```
python scripts/build-catalogue.py
python scripts/build-solar.py
python scripts/finalize-pages.py
```

Run the checks after changing content or calculation rules:

```
node tests/navigation.cjs
node tests/calculations.cjs
node tests/calculator-ui.cjs
node tests/interactions.cjs
python tests/check-site.py
```

`dist/navigation.js` must load synchronously at the start of head. Normal internal links explicitly use `_self`; modified clicks retain browser behaviour. Avoid a second routing handler or `window.open` for internal navigation. `finalize-pages.py` maintains old savings URLs and links.

`dist/calculations.js` contains pure math; `dist/calculators.js` renders the UI. Road-tax sources and checked policy end dates live in `dist/road-rules.js`. Unknown road tax returns null, never zero. Insurance zero means missing, not free. Commercial autos always show an incomplete subtotal because fitness/classification and local statutory fees need confirmation. Karnataka supplemental statutory fees remain unconfirmed and its result is labelled subtotal. All charges are estimates until a dealer/RTO confirms the invoice basis. Do not model petrol taxes for electric autos.

Source review date: 14 October 2026. State tax rules, subsidy deadlines and approved model lists require fresh checks before changing that date. The cited Karnataka 2026 amendment supersedes the older below-₹25-lakh exemption. PM E-DRIVE e2W dates differ from L5 and low-speed e-rickshaw dates. The listed autos are L5 passenger vehicles. State purchase incentives are not automatically deducted. Never infer model subsidy approval solely from catalogue category or ex-showroom price.

Rooftop presets are examples, not inferred facts about the user. Defaults use 5 equivalent peak-sun-hours and 80% performance, not six guaranteed generating hours. Direct consumption is capped by annual household consumption; export energy cannot also count as directly avoided grid purchases. Export credit starts at zero. Subsidy affects capital cost only after the user selects conditional eligibility. The grant model is for a new residential installation; extensions and prior grants need separate checks.

Browser visual QA was unavailable in this managed environment. Automated checks cover calculations, calculator events, navigation event behaviour, filters, galleries and local routes/assets. They do not prove behaviour of external browser extensions or host-frame link interception.

## December 23 public UI redesign

The public site is still buildless. The home and charging page markup are maintained in their existing `dist` HTML files; solar remains in `scripts/solar-content.html`, vehicle views in `scripts/build-catalogue.py`, and News in `news-content.json` and `scripts/render-news.py`. Each news story retains its stable ID, concise summary, detailed sections and original sources; optional photo fields include caption, author, source and licence. The news renderer generates archive and article routes, updates the sitemap and refreshes home catalogue/news statistics. To refresh only home statistics run `python scripts/build-home.py`. Keep shared CSS palette tokens and the white editorial theme. Model-specific charging figures are optional, with original source references; never infer a value from a battery size. The interactive charging meter and solar bars are based on the existing validated calculation inputs/results. The photos under `dist/assets/editorial/` are sourced and credited on the site (resized for the web).

The Explore EVs comparison shortlist is kept in the `compare` URL parameter, alongside the existing filters. The comparison dialog supports two or three models with existing photos, source-listed range, battery, price and price conditions, charging where documented, variants and availability. Do not infer missing specifications or rank unlike test cycles; the catalogue generator supplies the comparison fields.

## December 24 editorial refinement

The owner requested a less AI-generated look and feel. Keep the new, restrained editorial treatment: directly named page headings, the compact wordmark and underline navigation, real photography with adjacent credits, latest News above the home guide directory, plain guide and utility lists, subtle four-pixel borders on practical controls, and no floating decorative bento cards or hover motion. The News archive and articles use straightforward editorial serif headlines; article body text is sized for reading. The white/black/green brand palette, data, calculators, routes, compare state, source credits and accessibility semantics are unchanged. Home keeps `#catalogue-count`, `#news-article-count`, `#pathways` and `#daily-renew` for the existing build scripts and links. Do not reintroduce slogans or decoration in routine content updates.

## December 24 unified green colour revision

The earlier blue/yellow/green trial was rejected by the owner. Use one coordinated green family: deep evergreen hero bands, jade and leaf-green guide panels, a fresh mint/lime accent and readable white-on-green headings only in prominent introductions. Keep the neutral white reading surfaces, black article text, neutral car cards and editorial layout. Use shared CSS tokens; avoid unrelated blue and yellow topic accents, gradients, decorative widget grids and motion. These changes are CSS only; data, calculations, navigation and all content remain intact.

## Stylesheet cache freshness

The custom domain caches CSS for up to four hours. Every local stylesheet link is now versioned using the first 12 hexadecimal characters of its SHA-256 content hash. Run `python scripts/version_styles.py` after CSS-only changes and before validating or deploying; the existing page generators also run it automatically. The site test verifies that every local stylesheet link carries the current version. Do not edit hashes by hand or bypass this check.

## December 24 Showroom design (current direction)

The owner chose this from four designs. It replaces the look described in every design section above. Their rules on data, sources, credits and accessibility still apply.

- **Idea:** a plain, white showroom. Vehicle photos and real photographs bring the colour. The owner turned down bright green, marigold, blue and navy versions, and pages built around drawings.
- **Colour:** tokens are at the top of `dist/style.css`. One green for links and buttons, near-black for calculator answers and the footer, and pale green for tools. `--ground` matches the studio backdrop of the vehicle photos, so change both or neither.
- **Type:** Albert Sans, self-hosted in `dist/assets/fonts/` with its licence. The `-rupee` file holds only the ₹ sign.
- **Logo:** the original arrow square and lower-case wordmark, kept at the owner's request. Do not redraw it. Its colours do not follow the tokens.
- **Prices** are plain text (`.price`), with any condition underneath (`.price-note`).
- **Avoid:** drawings in place of photos, small labels above headings, arrows on internal links, and numbering that is not a sequence.
- **Stylesheets:** `style.css` is shared; `home.css`, `catalogue.css`, `charging.css`, `news-articles.css` and `about.css` are per section. Edit rules in place instead of adding overrides at the end.
- **Header and footer** come from `scripts/site_chrome.py` and are applied to every page by `finalize-pages.py`.
- **Home:** `scripts/build-home.py` writes the whole page. News uses the older three-column layout (tinted lead story, two beside it), and the calculator links are buttons, both at the owner's request. There is no vehicle search on it, at the owner's request. The popular cars and scooters are listed at the top of that script with the text that says what "popular" is based on. Update both together when new sales figures come out. The rooftop slider in `dist/home.js` uses `RenewCalc.solar` with the Solar page's planning defaults.
- **Photo backdrops:** each image in `vehicle-catalogue.json` has `backdrop`: `studio` (off-white #f4f5ef), `white`, or `photo` (a real location). A missing value is treated as `photo`.
- **News:** the archive keeps the original two-column format at the owner's request: green masthead, tinted lead story across the top, then pairs of stories under dark rules. `news.js` moves the tint to the first story showing after a filter or sort. Article pages use one centred column.
- **Tab icon:** `favicon.svg`, `favicon.ico` and `apple-touch-icon.png` show the logo mark. `site_chrome.py` adds them to every page; replace all three together.

- **Build order:** `build-catalogue.py`, `build-solar.py`, `render-news.py`, `finalize-pages.py`. `version_styles.py` stamps stylesheet, script and image links with a content hash, so no version number is raised by hand.
- **Page freshness:** `dist/_headers` tells browsers not to store pages, so a normal reload shows the latest version. Add a line there for any new top-level section.

## Public SEO origin: renewindia.org

`scripts/site_seo.py` owns the one canonical public origin: `https://renewindia.org`. It regenerates the sitemap from every actual `dist/**/index.html` route, synchronizes all three robots.txt mirrors, and generates each page's canonical, Open Graph URLs and basic WebPage structured data. Each content-generation script invokes it automatically; run `python scripts/site_seo.py` after manually adding or changing an index page. Do not hard-code hostnames into page templates, copy homepage SEO metadata to other routes, or hand-edit the generated sitemap. The Google verification file is not an index route and is left untouched. The existing paths, shared header/footer, CSS and interactive data are unchanged. The site integrity test checks the sitemap, robots, canonical tags, share image URLs and structured data against the public origin.

## Organic SEO maintenance

Use the Showroom design and current build sequence. Titles and descriptions for the catalogue and model pages live in `scripts/build-catalogue.py`; use India-specific, reader-friendly wording, not keyword lists. Historical vehicles without a current price stay explicitly historical. Top-level page heads are preserved by the respective generators; News archive metadata and related-story selection live in `scripts/render-news.py`. The optional `guideLinks` array in each News record is for a small number of genuinely useful internal guide links, with an existing relative URL and descriptive label. News related stories must share a substantive topic, not merely a general government-schemes label. Keep the existing design and calculators, no new dependencies or generated marketing articles.

The sitemap includes canonical content pages only. The old government-schemes and savings redirect wrappers remain functional for existing bookmarks but are excluded from the sitemap and canonicalised to their destination pages. They are not standalone articles. Site checks validate all 206 current canonical content routes and the legacy redirect canonicals, and automatically include new content routes.
