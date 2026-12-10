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

This is a build primitive, not yet the finished Lovelace card. The runtime adapter, editor, period-selection bridge, frontend resource registration and screenshot comparison remain separate acceptance items. In particular, the generated config must be included in the distributable integration package before a release.
