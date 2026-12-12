# Songs Compose

Songs Compose consists of a base `compose` class that provides reusable
functionality. The `compose.pre` and `compose.post` classes are used to
configure common tasks before and after installing modules, regardless of
the deployment mode.

Classes ending with `.prod` are intended for production mode, while
classes ending with `.stage` are intended for staging mode. Both share
the same common configuration.

## Using Songs During Development

When a feature is under development and is not yet ready for production,
its configuration should be added to the `.stage` compose only.

Once the feature is ready for production, its configuration should be
moved from the staging compose to the common compose (e.g. `compose.post`).
This ensures that each feature's configuration is maintained in one place.

If a configuration option is not shared between staging and production
and requires different values or settings in each environment, it should
be defined separately in both the staging and production compose files.

## License

Licensed under the GNU Lesser General Public License v3.0 or later
