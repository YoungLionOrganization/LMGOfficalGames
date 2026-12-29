# Publish to the LeoMiniGames store

## GitHub Actions

Open [Publish to LeoMiniGames](https://github.com/YoungLionOrganization/LMGOfficalGames/actions/workflows/publish-store.yml) and select `main`. Pushes and pull requests only build games.

1. Choose a folder ID, for example `harvest_pocket`, or leave `all`. Leave **approval** blank and run the preview. No store token is used.
2. Review the versions in the run summary. To approve, a repository maintainer or admin starts a **new** run on `main` with the same selection and pastes the summary's full `game@commit` value into **approval**.
3. Check the results for each uploaded game. For partial failures, preview again. A changed main commit, different selection or re-run cannot reuse that approval.

The manual dispatch itself is the approval. It covers the selected source revision and scope. The publisher checks the live catalog again, so `all` covers every eligible release at execution time. To limit approval to one game, specify its folder. Equal versions are skipped even if a package needs rebuilding. Use a new patch version for a replacement.

The publish step reads the Actions secret `RAW_ADMIN_TOKEN` through standard input. Never paste it into a workflow input. The role check applies to this workflow. Restrict who can modify trusted workflows and publisher code. RCC packages use zlib for Android compatibility.

## Local command

From the repository root, check all local versions against the public catalog.

```sh
python tools/publish_games.py
```

To publish new games and newer versions, run

```sh
python tools/publish_games.py --publish --rcc /path/to/rcc
```

Pass a game folder such as `harvest_pocket` to check or publish just that game.
On Windows, give `--rcc` the path to `rcc.exe`. You can omit it if `rcc` is on
`PATH` or `LMG_RCC` points to it.

The command reads `raw_admin_token` from the directory beside the repository
when there is a release to publish. Use `--token-file` for a different location.
A version check uses the public catalog and requires neither the token nor Qt.

Versions are compared numerically as `major.minor.patch`. The command skips
equal or older local versions. Pocket Factory Community is distributed through GitHub and is excluded from store publishing.

For each pending release, the command validates and builds the RCC, uploads it
and its icon, updates the store listing, and confirms the version and SHA-256.
If a release fails, the command exits with an error. Rerun the version check
to see which releases are still pending.
