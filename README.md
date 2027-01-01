# Homebrew tap

Install [Harpoon](https://harpoon.jdimarco.com/) on Apple silicon or x86-64 Linux.

```sh
brew install jackdimarco/tap/harpoon
harpoon --version
```

Run `harpoon` for the desktop app or `harpoon help` for the CLI. See the [guide](https://harpoon.jdimarco.com/docs/) for Kubernetes and MCP setup.

## Updates

```sh
brew update
brew upgrade harpoon
```

The formula installs the [published archives](https://github.com/jackdimarco/harpoon/releases/latest) with their fonts and Linux GPU library. It requires the same [runtime libraries](https://github.com/jackdimarco/harpoon#quickstart) as a manual install. No Blood compiler is needed.

## Maintenance

Harpoon pushes a tag such as `harpoon-v0.2.0` to this tap after publishing a stable GitHub release. The tag points to the tap’s current `main` commit and triggers verification of that exact Harpoon release.

To retry, run [Harpoon Actions](https://github.com/jackdimarco/homebrew-tap/actions/workflows/harpoon.yml) on `main`. Leave the tag blank for the latest stable release or enter a published tag such as `v0.2.0`.

The updater compares the release checksums with GitHub’s asset digests. Both operating systems install and test the same formula before the publishing job opens and rebase-merges an update PR. A changed checksum on an existing version stops the update for manual review.

To test a change, run `bash scripts/verify.sh` in the tap checkout at `$(brew --repository jackdimarco/tap)`. This installs or reinstalls Harpoon from that checkout.
