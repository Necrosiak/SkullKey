# Security

Only the latest release gets security fixes.

**To report a problem**, use the [private report form](https://github.com/Necrosiak/SkullKey/security/advisories/new). Only the maintainer can read it until a fix is out.

Never post a sign-in code, a token or a password. Read your logs before you share them, above all those written before 1.23.2.

What SkullKey does to protect you:

- Updates only come from this repository's releases, and are checked against the SHA-256 published by GitHub.
- Proton builds are checked against the SHA-512 of their project, and unpacked in a separate folder first.
- The tools for Epic, GOG and Amazon are fixed versions. Python packages and the GOG tool are checked against a known SHA-256.
- Jadeite and hpatchz, used for miHoYo games, are fixed versions checked against a known SHA-256. For Jadeite, that version is read from `jadeite.json` in this repository, which only changes once a new release has been checked.
- Downloaded archives are refused if they are far too large, or if a link leads outside their folder.
- The local port used by the dependencies page only accepts Steam's interface, with a key that changes at every start.
- Sign-in codes and account names are kept out of SkullKey's log.
- Releases have a build attestation: `gh attestation verify SkullKey.zip --repo Necrosiak/SkullKey`.
