from songs.registry import Base


class ComposePostStage(Base):
    """Compose to setup Odoo actions after installing modules.

    For stage mode only.
    """

    _name = "compose.post.stage"
    _inherit = "compose.post"

    @property
    def sys_params(self):
        """Extend to add params."""
        res = super().sys_params
        # Show ribbon for stage.
        res.update({"ribbon.name": "TEST"})
        return res
