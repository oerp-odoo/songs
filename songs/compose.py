import logging
from abc import abstractmethod

try:
    import psycopg2
except ModuleNotFoundError:
    # Allow to install songs even without psycopg2 to be able to use
    # same installation for all common packages (which not necessarily
    # have required deps for psycopg2 installed)
    psycopg2 = None
from songs.registry import Base

_logger = logging.getLogger(__name__)

if psycopg2 is None:
    _logger.warning("psycopg2 is not installed. songs will not work correctly.")

NEGATE = "!"
RWCU_KEY_MAP = {
    "r": "perm_read",
    "w": "perm_write",
    "c": "perm_create",
    "u": "perm_unlink",
}


def _rwcu_str_to_keys(s):
    _map = {}
    for i in s:
        key = i
        if NEGATE in _map:
            del _map[NEGATE]
            key = f"{NEGATE}{i}"
        _map[key] = 1
    return tuple(_map.keys())


def _convert_rwcu_str_to_vals(rwcu_str):
    rwcu = _rwcu_str_to_keys(rwcu_str)
    vals = {}
    for op in rwcu:
        val = True
        if op.startswith(NEGATE):
            val = False
            op = op[1:]
        key = RWCU_KEY_MAP[op]
        vals[key] = val
    return vals


class Compose(Base):
    """Base class to manage Odoo setup."""

    _name = "compose"

    _employee_group_xmlid = "base.group_user"

    def __init__(self, env):
        """Initiate compose object with Odoo environment."""
        self.env = env

    @property
    def sys_params(self):
        """Return system parameters to use in setup.

        Returns:
            system params key and values mapped.
            dict

        """
        return {}

    @property
    def employee_groups(self):
        """Return set of group XMLIDs."""
        return set()

    @property
    def no_employee_groups(self):
        """Return set of group XMLIDs.

        These groups should be removed from implied groups
        on `base.group_user` group.
        """
        return set()

    @property
    def lang_codes(self):
        """Return set of language locale codes."""
        return set()

    @property
    def access_rights_update_spec(self):
        """Return access rights to use in setup.

        Spec expects set of two item tuples, where first item is RWCU
        operations as string and second, XMLID for access right to be
        modified.

        E.g. ('!rw!c', module.myxmlid), means to set
            read=False,
            write=True,
            create=False

        Returns:
            access rights (RWCU:str, xmlid:str) mapped.
            set

        """
        return set()

    @property
    def active_xmlids(self):
        """Return XMLIDs that should be activated."""
        return set()

    @property
    def inactive_xmlids(self):
        """Return XMLIDs that should be deactivated."""
        return set()

    def _generate_records(self, xmlids, skip_not_found=True):
        for xmlid in xmlids:
            try:
                yield self.env.ref(xmlid)
            except ValueError:
                if skip_not_found:
                    _logger.warning("XMLID %s was not found, skipping.", xmlid)
                    continue
                raise

    def _group_records(self, xmlids):
        groups = {}
        for record in self._generate_records(xmlids):
            _name = record._name
            groups.setdefault(_name, self.env[_name])
            groups[_name] |= record
        return groups

    def archive_records(self, xmlids):
        """Archive records using xmlids."""
        for records in self._group_records(xmlids).values():
            records.action_archive()

    def unarchive_records(self, xmlids):
        """Unarchive records using xmlids."""
        for records in self._group_records(xmlids).values():
            records.action_unarchive()

    def set_sys_params(self):
        """Set system parameters."""
        ICP = self.env["ir.config_parameter"]
        if hasattr(ICP, 'set_param'):
            set_param = ICP.set_param
        else:
            # Since odoo 20, there is no set_param, but set_str can
            # be used as equivalent one here.
            set_param = ICP.set_str
        for key, val in self.sys_params.items():
            set_param(key, val)

    def get_employee_groups(self, xmlids):
        """Get groups to set/unset on `base.group_user` group."""
        groups = self.env["res.groups"]
        for xmlid in xmlids:
            groups |= self.env.ref(xmlid)
        return groups

    def set_employee_groups(self):
        """Imply groups on `base.group_user` group."""
        for group in self.get_employee_groups(self.employee_groups):
            self.env.ref(self._employee_group_xmlid)._apply_group(group)

    def unset_employee_groups(self):
        """Imply groups not on `base.group_user` group."""
        for group in self.get_employee_groups(self.no_employee_groups):
            self.env.ref(self._employee_group_xmlid)._remove_group(group)

    def activate_langs(self):
        """Install specified languages."""
        ResLang = self.env["res.lang"]
        for code in self.lang_codes:
            ResLang._activate_lang(code)

    # Company options

    def get_companies_spec(self):
        """Return company options spec by name or for all companies.

        Options for specific company, overwrite options for all
        companies.

        `base` is used for all companies, unless its overwritten by
        specific company.

        E.g.

        {
            'base': {'log_cancelled_activities': True},
            'companies': {
                'C1': {'crm_tree_view_default_pipeline': True},
                'C2': {'log_cancelled_activities': False},
            },
        }
        """
        return {
            "base": {},
            "companies": {},
        }

    def set_companies_spec(self):
        """Set company options using spec."""
        companies = self.env["res.company"].search([])
        spec = self.get_companies_spec()
        base_opts = spec["base"]
        for company in companies:
            company_opts = spec["companies"].get(company.name, {})
            opts = dict(base_opts, **company_opts)
            if not opts:
                continue
            company.write(opts)

    @abstractmethod
    def run(self):
        """Run all intended actions to setup Odoo."""
        raise NotImplementedError(
            "'run' method needs to be implemented to use Compose."
        )

    def _update_access_rights(self):
        """Update access rights."""
        if psycopg2 is None:
            _logger.warning(
                "_update_access_rights is ignored. psycopg2 is not installed"
            )
            return
        for rwcu_str, xmlid in self.access_rights_update_spec:
            rwcu_vals = _convert_rwcu_str_to_vals(rwcu_str)
            set_cols = ", ".join(f"{k} = {v}" for k, v in rwcu_vals.items())
            try:
                self.env.cr.execute(
                    """
                    UPDATE ir_model_access
                    SET %s
                    WHERE id = %s
                    """,
                    (
                        psycopg2.extensions.AsIs(set_cols),
                        self.env.ref(xmlid).id,
                    ),
                )
            except ValueError as e:
                _logger.warning("Failed to update XML ID: %s Error: %s", xmlid, e)
                continue
