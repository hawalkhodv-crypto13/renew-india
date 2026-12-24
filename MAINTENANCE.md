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
