# Security

Only the latest release gets security fixes.

**To report a problem**, open an [issue](https://github.com/Necrosiak/SkullKey/issues). If the details could help someone attack other players, leave them out and just ask for a private contact.

Never post a sign-in code, a token or a password. Read your logs before you share them, above all those written before 1.23.2.

What SkullKey does to protect you:

- Updates only come from this repository's releases, and are checked against the SHA-256 published by GitHub.
- Proton builds are checked against the SHA-512 of their project, and unpacked in a separate folder first.
- The tools for Epic, GOG and Amazon are fixed versions. Python packages and the GOG tool are checked against a known SHA-256.
- The local port used by the dependencies page only accepts Steam's interface, with a key that changes at every start.
- Sign-in codes are kept out of SkullKey's log.
