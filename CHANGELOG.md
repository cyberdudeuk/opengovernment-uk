# Changelog

Notable changes to this repository, newest first.

## Unreleased

### Fixed (2026-11-29)

- Values from the page's data are escaped wherever the page writes them into HTML attributes or the chain and facts panels; the six CodeQL js/xss-through-dom alerts on the portal page are resolved, with a guard in CI (OG-D85)

### Added (2026-11-29)

- Companies owned by councils and NHS trusts that ONS does not list: 24, read from the Companies House register with their status and corporate owners, in the trading fund and public corporation trees; a new NHS group (OG-R51; prompted by gds-dtx discussion 3)
- Lothian Buses now sits under Edinburgh Transport Holdings and The City of Edinburgh Council instead of "owner not yet established" (OG-D83)

- ADR 0001
- dependabot
- CodeQL (actions, javascript-typescript, python)
