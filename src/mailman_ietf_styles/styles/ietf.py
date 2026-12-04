"""IETF default list styles."""

import configparser

from mailman.config import config
from mailman.interfaces.mailinglist import DMARCMitigateAction
from mailman.interfaces.styles import IStyle

# "Legacy" is upstream Mailman's naming (from the 2->3 migration), not a
# deprecation marker.  These are the standard built-in styles and the only
# concrete IStyle implementations Mailman ships.  We call their apply() first
# to initialise all required list attributes before adding IETF customisations.
from mailman.styles.default import LegacyAnnounceOnly, LegacyDefaultStyle
from zope.interface import implementer

__all__ = [
    'IETFDefaultStyle',
    'IETFAnnounceStyle',
]

DEFAULT_ALLOWLIST_FQDN = '@global-allowlist@ietf.org'

_legacy_default = LegacyDefaultStyle()
_legacy_announce = LegacyAnnounceOnly()


def _get_allowlist_address():
    """Read the global allowlist FQDN from the plugin's configuration file.

    The path is set via ``configuration`` in the ``[plugin.ietf_styles]``
    section of mailman.cfg (same pattern as mailman-hyperkitty).  The file
    is a standard .cfg with a ``[general]`` section.
    """
    for name, section in config.plugin_configs:
        if name == 'ietf_styles':
            cfg_path = section['configuration']
            if cfg_path:
                cp = configparser.ConfigParser()
                cp.read(cfg_path)
                return cp.get(
                    'general', 'global_allowlist_fqdn',
                    fallback=DEFAULT_ALLOWLIST_FQDN,
                )
    return DEFAULT_ALLOWLIST_FQDN


def _add_global_allowlist(mailing_list):
    """Add the global allowlist to accept_these_nonmembers."""
    address = _get_allowlist_address()
    if not mailing_list.accept_these_nonmembers:
        mailing_list.accept_these_nonmembers = [address]
    elif address not in mailing_list.accept_these_nonmembers:
        mailing_list.accept_these_nonmembers.append(address)


def _set_dmarc_defer_to_mta(mailing_list):
    """Leave DMARC mitigation to the MTA.

    ``defer_to_mta`` (value 5) exists only in the ietf-tools Mailman fork, so
    it is looked up by name at apply time rather than at import time.
    """
    mailing_list.dmarc_mitigate_action = DMARCMitigateAction['defer_to_mta']


@implementer(IStyle)
class IETFDefaultStyle:
    """IETF discussion list: default settings + global allowlist + DMARC
    mitigation deferred to the MTA."""

    name = 'ietf-default'
    description = (
        'IETF discussion list with global allowlist for cross-posting '
        'and DMARC mitigation deferred to the MTA.'
    )

    def apply(self, mailing_list):
        _legacy_default.apply(mailing_list)
        _add_global_allowlist(mailing_list)
        _set_dmarc_defer_to_mta(mailing_list)


@implementer(IStyle)
class IETFAnnounceStyle:
    """IETF announce list: announce settings + DMARC mitigation deferred to
    the MTA, NO global allowlist."""

    name = 'ietf-announce'
    description = (
        'IETF announce-only list (no global allowlist) with DMARC '
        'mitigation deferred to the MTA.'
    )

    def apply(self, mailing_list):
        _legacy_announce.apply(mailing_list)
        _set_dmarc_defer_to_mta(mailing_list)
