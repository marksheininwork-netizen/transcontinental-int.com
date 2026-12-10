# Transcontinental website: migration notes

This repository is a static copy of https://transcontinental-int.com, which was built on Base44.
Every page's text, picture and document is kept the same. The live site and its domain have not been changed.

## Layout

| Path | What it is |
|---|---|
| `site/` | The finished website. Serve this folder as-is (any static host, or GitHub Pages). |
| `source-snapshot/` | Snapshots of every live page taken on 9 and 10 December 2026, plus the original app bundle and stylesheet. |
| `scripts/build.py` | Rebuilds `site/` from the snapshots: `python3 -I scripts/build.py source-snapshot site` |
| `scripts/extras.py` | Adds `404.html`, `sitemap.xml`, `robots.txt` and `.nojekyll`: `python3 -I scripts/extras.py site` |
| `scripts/parity.py` | Checks every page against its snapshot: `python3 -I scripts/parity.py source-snapshot site` |
| `scripts/fetch_assets.py` | Copies the original pictures and PDFs into `site/` (run by the workflow below). |
| `scripts/rebase.py` | Makes a copy of `site/` that works under a sub-path, for a GitHub Pages project preview. |
| `static/assets/` | The original stylesheet, plus `site.js`, which recreates the site's interactive parts without React. |

## Pictures and documents

`site/assets-manifest.json` lists every picture and PDF with the original address it came from
(Base44 media, Unsplash and the Base44 favicon). They are not in the repository yet, because the build
machine could not reach those hosts. Run **Actions > Fetch original images > Run workflow** once: it
downloads the files into `site/images` and `site/documents` and commits them. After that the site
does not depend on Base44 at all.

The workflow was run on 10 December 2026 and copied 58 of the 63 files, including all 7 PDFs.
The other 5 are Unsplash photos that Unsplash no longer has (it answers "404 Not Found" for the exact
addresses the live site uses), so they are already missing on the live site, which hides broken
pictures and shows the dark background instead. This copy does the same. They are the top photos of
Services, Track Order and Air Freight, and the photos of blog posts s5 and s9 (also on their Blog
cards). Replacing them would be a change from the original, so it is left for a decision.

The 7 PDFs are: AML Policy, Hong Kong audit reports 2023, 2024 and 2025, Prohibited Cargo Policy,
Risk Assessment Policy and Sanctions Compliance Policy.

## Pages and addresses

Every page keeps its original address (`/Contact`, `/AirFreight`, `/BlogPostPage?id=s3` and so on).
`/` and `/Home` both show the home page. The original site opened a page whatever the capital letters
(`/contact`); `404.html` repeats that with a redirect, and also sends kebab-case addresses such as
`/air-freight` to their page. Any other address shows the original "Page Not Found" screen.

## What works as on the original

Header menus and More dropdown, mobile menu, the search box (same index of 34 entries), cookie notice
(same wording, same `tc_cookie_consent` storage key), the full accessibility panel (same options and
saved-settings key), the home page slider and service tabs, the three-step quote form, the
slide-to-verify checks, Track Order, the blog list and all 9 blog posts, the document pages with their
PDF viewers and download links, and the Google map.

## What changed on purpose

- **Forms send by email.** On Base44 the Contact form and the quote form saved to Base44's database.
  Here they open the visitor's email program with a message to tcl@transcontinental-int.com, filled in
  with what they typed. The "Message Sent!" and "Quote Submitted" screens are unchanged. A form service
  such as Formspree can be added later if messages should arrive without the visitor's email program.
- **No sign-in.** The "Login / Sign Up" link and the `/Profile` page used Base44 accounts, which do not
  exist outside Base44, so they are left out.
- **Chat button.** The round chat button in the corner opened an AI chat that ran on Base44. It now
  opens the Contact page.

## Check against the live site

`scripts/parity.py` compares each page, in the state a visitor first sees, with its snapshot:
every line of visible text in order, every link, every picture (including background pictures),
every PDF, and the tab title. The two changes above (sign-in link, chat button) are the only
differences and are allowed for in the script. Result:

| Page | Title | Text lines | Links | Pictures | PDFs and map | Result |
|---|---|---|---|---|---|---|
| `/` | Transcontinental | 102 | 31 | 7 | 1 | Match |
| `/Accessibility` | Accessibility | Transcontinental | 71 | 26 | 1 | 1 | Match |
| `/AirFreight` | Air Freight | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/Blog` | Blog | Transcontinental | 90 | 23 | 10 | 1 | Match |
| `/CEOMessage` | CEO Message | Transcontinental | 66 | 25 | 2 | 1 | Match |
| `/CarbonNeutral` | Carbon Neutral | Transcontinental | 74 | 24 | 3 | 1 | Match |
| `/Company` | Company | Transcontinental | 78 | 24 | 2 | 1 | Match |
| `/Contact` | Contact | Transcontinental | 67 | 26 | 1 | 2 | Match |
| `/CookiesPolicy` | Cookies Policy | Transcontinental | 111 | 25 | 1 | 1 | Match |
| `/CustomsClearance` | Customs Clearance | Transcontinental | 61 | 24 | 3 | 1 | Match |
| `/DocumentAML` | Document AML | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentAudit2023` | Document Audit2023 | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentAudit2024` | Document Audit2024 | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentAudit2025` | Document Audit2025 | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentCompliance` | Document Compliance | Transcontinental | 64 | 24 | 1 | 1 | Match |
| `/DocumentProhibited` | Document Prohibited | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentRisk` | Document Risk | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/DocumentSanctions` | Document Sanctions | Transcontinental | 51 | 26 | 1 | 4 | Match |
| `/Documents` | Documents | Transcontinental | 84 | 33 | 1 | 1 | Match |
| `/DomesticShipping` | Domestic Shipping | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/FourPL` | Four PL | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/GetQuote` | Get Quote | Transcontinental | 56 | 23 | 1 | 1 | Match |
| `/GlobalNetwork` | Global Network | Transcontinental | 87 | 25 | 5 | 1 | Match |
| `/Home` | Transcontinental | 102 | 31 | 7 | 1 | Match |
| `/MetalsTrading` | Metals Trading | Transcontinental | 71 | 24 | 3 | 1 | Match |
| `/PrivacyPolicy` | Privacy Policy | Transcontinental | 123 | 27 | 1 | 1 | Match |
| `/ProjectLogistics` | Project Logistics | Transcontinental | 61 | 24 | 3 | 1 | Match |
| `/RailFreight` | Rail Freight | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/RoadFreight` | Road Freight | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/SeaFreight` | Sea Freight | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/Services` | Services | Transcontinental | 88 | 24 | 2 | 1 | Match |
| `/TermsConditions` | Terms Conditions | Transcontinental | 88 | 27 | 1 | 1 | Match |
| `/Testimonials` | Testimonials | Transcontinental | 131 | 25 | 1 | 1 | Match |
| `/TrackOrder` | Track Order | Transcontinental | 47 | 23 | 1 | 1 | Match |
| `/Warehousing` | Warehousing | Transcontinental | 69 | 24 | 3 | 1 | Match |
| `/WoodTrading` | Wood Trading | Transcontinental | 71 | 24 | 3 | 1 | Match |
| `/BlogPostPage` | Blog Post Page | Transcontinental | 46 | 23 | 0 | 1 | Match |
| `/BlogPostPage?id=s1` | Blog Post Page | Transcontinental | 61 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s2` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s3` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s4` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s5` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s6` | Blog Post Page | Transcontinental | 61 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s7` | Blog Post Page | Transcontinental | 61 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s8` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |
| `/BlogPostPage?id=s9` | Blog Post Page | Transcontinental | 59 | 23 | 2 | 1 | Match |

The parts that only appear after a click (slides 2 and 3, tabs 2 to 5, quote steps 2 and 3, success
screens) have no snapshot of their own; they are built from the original app's own text, read from
the bundle in `source-snapshot/app.js`. A browser test of those parts passed 60 of 60 checks.

## Publishing

Nothing here touches the live domain. To preview on GitHub Pages, turn Pages on
(Settings > Pages > Source: GitHub Actions) and run **Actions > Preview deploy (GitHub Pages)**.
Switching transcontinental-int.com to this copy is a DNS change, to be done only once it is approved.
