# Build frontend configuration

The original electricity and gas YAML files under `legacy/` are the canonical, preserved sources. Their JavaScript template blocks must remain strings; they must not be evaluated or rewritten by the build.

Run:

```bash
python -m pip install -r requirements-build.txt
python scripts/build_frontend.py
```

This generates:

- `custom_components/bolletta/www/legacy-electricity-config.js`
- `custom_components/bolletta/www/legacy-gas-config.js`

Each module exports the parsed original `custom:button-card` object. The generated files are deterministic and must never be edited manually.

Check that both committed/generated assets match their sources:

```bash
python scripts/build_frontend.py --check
```

The build deliberately fails if a source is not a `custom:button-card` root or no longer has its expected `custom_fields` mapping. Parsing uses PyYAML's safe loader; no JavaScript template is executed during the build.

The generated modules are imported by `www/bolletta-card.js` and `www/bolletta-gas-card.js`. Each wrapper delegates rendering to the original `custom:button-card` configuration. CI verifies the conversion, checks wrapper JavaScript syntax and behavior, and commits generated modules to the development branch when sources change.

Runtime verification in Home Assistant and screenshot comparison remain mandatory before claiming visual fidelity or preparing a release.
