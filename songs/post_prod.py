import anthem
from songs.registry import Registry


@anthem.log
def main(ctx):
    """Post set up prod data."""
    Registry.registry["compose.post.prod"](ctx.env).run()
