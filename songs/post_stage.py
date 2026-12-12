import anthem
from songs.registry import Registry


@anthem.log
def main(ctx):
    """Post set up stage data."""
    Registry.registry["compose.post.stage"](ctx.env).run()
