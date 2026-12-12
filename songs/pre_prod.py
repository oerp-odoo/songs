import anthem
from songs.registry import Registry


@anthem.log
def main(ctx):
    """Pre set up prod data."""
    Registry.registry["compose.pre.prod"](ctx.env).run()
