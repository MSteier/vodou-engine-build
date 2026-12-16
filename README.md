# vodou-engine-build

Builds Qt WebEngine with MP4 (H.264) support for the
[Vodou browser](https://github.com/MSteier/Vodou-Web-Browser).

Standard Qt WebEngine builds leave out the decoders most MP4 videos need, so
sites that rely on them don't work fully. This repository builds the same
engine from Qt's official source with those decoders turned on.

| Piece | Version |
|---|---|
| Qt | 6.12.1 |
| Qt WebEngine | 6.140.0 |

The build must match the versions in Vodou's `.venv`. A mismatch can load and
then crash.

## Workflows

- **Preflight**: a short test run. It checks disk space, the compiler, the
  source download, and that the codec option turns on. Run this first.
- **Build**: not written yet. It comes after Preflight passes.

To run one: **Actions** → pick the workflow → **Run workflow**.

## Status

Experimental. H.264 is covered by patents, and sharing a build that includes it
may need a license. Nothing here is published as a release.
