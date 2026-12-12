from songs.registry import Base


class ComposePre(Base):
    """Compose to setup Odoo actions before installing any modules."""

    _name = "compose.pre"
    _inherit = "compose"

    @property
    def sys_params(self):
        """Extend to add params."""
        res = super().sys_params
        res.update({"web.base.url.freeze": "True"})
        return res

    def run(self):
        """Override to setup pre compose run."""
        self.set_sys_params()
        self.activate_langs()

    # Call this for environments that find it useful.
    def normalize_lang_settings(self):
        lang_en = self.env.ref("base.lang_en")
        lang_en.write(
            {
                "date_format": "%Y-%m-%d",
                # More convenient to have first day of the week as Monday by
                # default
                "week_start": "1",
            }
        )
