import anthem
from songs.registry import Registry


@anthem.log
def main(ctx):
    """Pre set up stage data."""
    Registry.registry["compose.pre.stage"](ctx.env).run()
