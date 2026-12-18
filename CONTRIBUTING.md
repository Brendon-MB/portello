# Contributing

Open changes against main in BRENDON-MB/portello. Describe the problem, resulting behaviour and validation. Preserve custom branding, existing accounts and saved page content when changing defaults. Add database migrations for schema changes and retain historical migrations and attribution.

Install requirements-dev.txt in a virtual environment and run pytest. Never commit live databases, .env files, keys or personal screenshots. Keep translations, release metadata and documentation aligned with user-visible changes.

Use neutral sample branding and example.com domains in public documentation, fixtures and screenshots. Keep personal deployment configurations outside the repository. Review release descriptions and downloadable archives as well as source changes before publishing.

### Interface wording and language catalogs

When adding or changing visible interface text, register the translation key in the English catalog and fixed-interface key list, and keep all bundled language catalogs aligned. Preserve existing keys, placeholders and saved overrides. Use British spelling for bundled English text. New labels without a reviewed translation use an explicit English fallback until translated; do not claim those fallbacks are reviewed translations.

Use Title Case for English headings, button labels and action links, preserving product names, acronyms and placeholders. Apply casing to the catalog display value rather than changing stable keys or imposing English casing on other languages.

Use conventional English Title Case: lowercase internal articles, short conjunctions and prepositions (for example Create a Page, Add a Block and Report an Issue). Capitalise the first and last words and preserve verb particles such as Sign In. Keep acronyms, product names and placeholders intact. Run `python scripts/check_interface_title_case.py`; use `--fix` to correct bundled English display values and matching English fallbacks without changing translation keys or reviewed translations.
