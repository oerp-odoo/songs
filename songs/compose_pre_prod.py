from songs.registry import Base


class ComposePreProd(Base):
    """Compose to setup Odoo actions before installing any modules.

    For production mode only.
    """

    _name = "compose.pre.prod"
    _inherit = "compose.pre"
