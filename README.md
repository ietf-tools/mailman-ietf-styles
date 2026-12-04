# mailman-ietf-styles

IETF list styles for Mailman 3. Provides two styles applied at list creation time:

- **ietf-default** — Standard discussion list with `@global-allowlist@ietf.org` in `accept_these_nonmembers`
- **ietf-announce** — Announce-only list (no global allowlist)

Both styles set `dmarc_mitigate_action` to `defer_to_mta` (5). `defer_to_mta` exists only in the [ietf-tools Mailman fork](https://github.com/ietf-tools/mailman), which this package depends on (pinned to a commit on its `main` branch; requires Python 3.10+). Applying either style on upstream Mailman raises `KeyError`.

## Installation

```
pip install git+https://github.com/ietf-tools/mailman-ietf-styles.git@1.1.0
```

## Configuration

Add to `mailman.cfg`:

```ini
[plugin.ietf_styles]
class: mailman_ietf_styles.plugin.IETFStylesPlugin
enabled: yes
component_package: mailman_ietf_styles

[styles]
default: ietf-default
```

The global allowlist address defaults to `@global-allowlist@ietf.org` and can be overridden with the `GLOBAL_ALLOWLIST_FQDN` environment variable.
