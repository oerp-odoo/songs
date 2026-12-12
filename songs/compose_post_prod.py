from songs.registry import Base


class ComposePostProd(Base):
    """Compose to setup Odoo actions after installing modules.

    For production mode only.
    """

    _name = "compose.post.prod"
    _inherit = "compose.post"

    @property
    def sys_params(self):
        """Extend to add params."""
        res = super().sys_params
        # Hide ribbon for production.
        res.update({"ribbon.name": "False"})
        return res
