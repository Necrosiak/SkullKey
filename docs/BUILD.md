# SkullKey: manual install and building from source

[← Back to the README](../README.md)

## Automatic updates

Decky owns the plugin's top-level directory, so the built-in updater can rewrite existing files but cannot create new ones there. A release that adds a file at the top level has to be installed the normal way, with *Install plugin from URL*. The release notes say so whenever that is the case.

## Build from source

```bash
pnpm install && pnpm run build
sudo bash install-local.sh
```

Then open the plugin and install the store dependencies from **Settings → Dependencies**.
