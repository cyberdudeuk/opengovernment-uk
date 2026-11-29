# Changelog

Notable changes to this repository, newest first.

## Unreleased

### Fixed (2026-11-29)

- Data from the page's embedded JSON reached the HTML unescaped in five attribute values (stat tiles, the timeline and the tree tabs), and the Trace view built HTML from whatever id a clicked element carried. All five are now escaped, and the Trace, profile and fallback builders accept only ids that are in the register. New check `c_html_attrs_escaped`, with a negative test, fails on any unescaped attribute value in the page script (OG-D85; CodeQL js/xss-through-dom on pull request 11)

### Added (2026-11-29)

- Companies owned by councils and NHS trusts that ONS does not list: 24, read from the Companies House register with their status and corporate owners, in the trading fund and public corporation trees; a new NHS group (OG-R51; prompted by gds-dtx discussion 3)
- Lothian Buses now sits under Edinburgh Transport Holdings and The City of Edinburgh Council instead of "owner not yet established" (OG-D83)

- ADR 0001
- dependabot
- CodeQL (actions, javascript-typescript, python)
