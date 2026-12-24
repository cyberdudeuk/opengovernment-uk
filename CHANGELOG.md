# Changelog

Notable changes to this repository, newest first.

## Unreleased

### Fixed (2026-12-24)

- The portal and the reference data link DCAT-AP-UK and the GitHub Repos Asset Catalogue at gds-dtx, where both projects moved on 9 December 2026. GitHub does not redirect Pages sites after a move.
- The portal's QR code is redrawn with qrcode 8.3.1, which Dependabot #23 brought in. The new version draws the same link with a different pattern, so the committed docs/index.html no longer matched a fresh build and Checks failed (OG-D76 freshness check). Only the QR code's SVG changes.

### Added (2026-12-05)

- A mirror to Microsoft Fabric OneLake (.github/workflows/onelake-mirror.yml, .onelake-mirror.yaml): the register's data, published files, sources and evidence are copied to a Fabric lakehouse under Files/opengovernment-uk/, and everything shaped like a table becomes a Delta table starting ogu_ (about 130), so the register shows in the OneLake catalog. Each file's licence, as in REUSE.toml, is recorded in ogu_mirror_manifest. Uses the shared mirror script in cyberdudeuk/dq-commons, into the same lakehouse as dq-commons and the GitHub repos asset catalogue. Signs in through an Entra ID federated credential, so no secret is stored; does nothing until four repository variables are set

### Fixed (2026-12-01)

- One loader for the register's records (tools/spine.py), so a correction reaches every page and feed alike (OG-D86)
- BIST now lists both its predecessors, DSIT and the Department for Business and Trade, as GOV.UK records (OG-D87)
- 538 ONS-only records no longer show ONS's classification date as the date they started; it is shown, labelled, as the date ONS's classification applies from (OG-D88)
- Open bodies under a closed parent are listed with what the sources say, and a new case stops the build (OG-D89)
- BIST's start date is 21 July 2026, not 1 January; UK Shared Business Services and British Technology Investments are executive NDPBs. Each correction shows its source on the profile (OG-D90)
- Four places on the nations and org chart pages where a value read back from the page reached HTML unescaped (CodeQL; OG-D91)

### Fixed (2026-11-29)

- Values from the page's data are escaped wherever the page writes them into HTML attributes or the chain and facts panels; the six CodeQL js/xss-through-dom alerts on the portal page are resolved, with a guard in CI (OG-D85)

### Added (2026-11-29)

- Companies owned by councils and NHS trusts that ONS does not list: 24, read from the Companies House register with their status and corporate owners, in the trading fund and public corporation trees; a new NHS group (OG-R51; prompted by gds-dtx discussion 3)
- Lothian Buses now sits under Edinburgh Transport Holdings and The City of Edinburgh Council instead of "owner not yet established" (OG-D83)

- ADR 0001
- dependabot
- CodeQL (actions, javascript-typescript, python)
