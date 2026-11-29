# Changelog

Notable changes to this repository, newest first.

## Unreleased

### Fixed (2026-11-29)

- Data from the page's embedded JSON reached the HTML unescaped in five attribute values (stat tiles, the timeline and the tree tabs), and the Trace view built HTML from whatever id a clicked element carried. All five are now escaped, and the Trace, profile and fallback builders accept only ids that are in the register. New check `c_html_attrs_escaped`, with a negative test, fails on any unescaped attribute value in the page script (OG-D85; CodeQL js/xss-through-dom on pull request 11)
- A wider scan found ten further attribute values built from the data without escaping (area cards, local-government tiers, nation colours and section ids). All now go through `esc()`, and the OG-D85 check covers every attribute value in the page script, not just `data-n` and `class` (it flags ten sites on the old code).
- Every profile link and icon is built by `toHash()` and `icon()`. Both now end in `esc()` (OG-D86, checked against the page patcher). This changes no output, because `toHash()` already kept only letters, digits and hyphens, but the code scanner did not count that as escaping and raised four alerts on this pull request.
- Defect found in this work: the first commit rebuilt the page with the patcher alone, and the freshness check (OG-D76) caught the missing dataset block. The page is now rebuilt with every CI step.

### Added (2026-11-29)

- Companies owned by councils and NHS trusts that ONS does not list: 24, read from the Companies House register with their status and corporate owners, in the trading fund and public corporation trees; a new NHS group (OG-R51; prompted by gds-dtx discussion 3)
- Lothian Buses now sits under Edinburgh Transport Holdings and The City of Edinburgh Council instead of "owner not yet established" (OG-D83)

- ADR 0001
- dependabot
- CodeQL (actions, javascript-typescript, python)
