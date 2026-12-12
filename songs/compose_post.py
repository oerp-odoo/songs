from songs.registry import Base


class ComposePost(Base):
    """Compose to setup Odoo actions after installing modules."""

    _name = "compose.post"
    _inherit = "compose"

    def run(self):
        """Override to setup post compose run."""
        self.set_sys_params()
        self.set_employee_groups()
        self.unset_employee_groups()
        self.set_companies_spec()
        self._update_access_rights()
        self.archive_records(self.inactive_xmlids)
        self.unarchive_records(self.active_xmlids)

    @property
    def sys_params(self):
        res = super().sys_params
        return res
