Songs Compose
#############

Songs compose consists of base :code:`compose` class that provides reusable
functionality. :code:`compose.pre` and :code:`compose.post` are classes to set
up common data before and after installing modules in any mode.

Classes ending with :code:`.prod` are meant for production mode, where
:code:`.stage` for stage mode respectively. These classes share common setup.

Using Songs During Development
==============================

If feature is developed and it is not yet ready for production, its setup must
be put in :code:`.stage` compose only. When its ready, then it must be moved
from stage to common compose (e.g. :code:`compose.post`). In this case feature
setup must be set in one place only. If option is not common and must be
different in both production and stage modes, then those should be added in
both production and stage with their different setup.
