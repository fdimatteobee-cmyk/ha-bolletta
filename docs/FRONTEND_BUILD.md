# Build frontend configuration

The electricity card's YAML under `legacy/` is the canonical, preserved source. Its JavaScript template blocks must remain strings; they must not be evaluated or rewritten by the build.

Run:

```bash
python -m pip install -r requirements-build.txt
python scripts/build_frontend.py
```

This generates `custom_components/bolletta/www/legacy-electricity-config.js`, a JavaScript module exporting the parsed original card object. The generated file is deterministic and must never be edited manually.

Check that the committed/generated asset matches the source:

```bash
python scripts/build_frontend.py --check
```

The build deliberately fails if the source is not a `custom:button-card` root or no longer has its expected `custom_fields` mapping. Parsing uses PyYAML's safe loader; no JavaScript template is executed during the build.

This build output is imported by `www/bolletta-card.js`, which delegates rendering to the original `custom:button-card` configuration. The wrapper, initial-period visual editor, period-selection bridge and static resource serving are implemented. The generated module is committed to the development branch; the CI push workflow refreshes it whenever the canonical YAML changes. Runtime verification in Home Assistant and screenshot comparison remain mandatory before claiming visual fidelity or preparing a release.
