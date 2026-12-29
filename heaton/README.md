# The Heaton Family Archive

Static family tree and historical archive for the Heaton family (centered on Dean Reed Heaton and Anne Louise DeCourcey, with twelve generations of Heaton ancestors and the Reed/Hamilton lines).

## Living-Person Privacy Policy

Living relatives (anyone with no recorded death born after 1916, or whose status is unknown) follow one consistent rule across all three family sites (`first_name_photo`, enforced at build time by `tools/privacy_lock.py`):

- **Shown:** first name, approved profile photo (or standard silhouette), and position in the tree.
- **Removed:** surnames, middle and maiden names, birth dates/years, ages, places, marriage dates, notes, events, sources, name variants, and comments. Applies to spouses, partners, and stepchildren as well.
- **Deceased relatives:** retain full documented details, with any living spouse's/child's private details removed.
- **Photo hygiene:** living photos use non-identifying filenames (`assets/photos/living/<firstname>.jpg`) and neutral alt text.
- **Search engines:** all pages include `<meta name="robots" content="noindex, nofollow">` and `robots.txt` disallows crawling.

## Build Pipeline

```bash
python3 tools/heaton_config_write.py
python3 tools/build_explorer_data.py
python3 tools/build_landing.py
python3 tools/build_stories.py
python3 tools/export_gedcom.py
python3 tools/build_genealib.py
python3 tools/privacy_lock.py check
```
