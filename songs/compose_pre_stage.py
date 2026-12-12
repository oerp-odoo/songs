from songs.registry import Base


class ComposePreStage(Base):
    """Compose to setup Odoo actions before installing any modules.

    For stage mode only.
    """

    _name = "compose.pre.stage"
    _inherit = "compose.pre"
