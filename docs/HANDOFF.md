# Contributing to gnn-domain-astronomy

Work from a clean checkout of [main](https://github.com/ActiveInferenceInstitute/gnn-domain-astronomy). Run `PYTHON=python3.15 sh run.sh check`, then repeat with Python 3.14. Check changes against the [model documentation](methods.md) and declared settings. The earlier repository identifiers are retained for digest verification. A study ID in a receipt is independent of the current branch name.

The offline ancestry regressions use temporary Git repositories, so `sh run.sh check` works in a source archive with Git installed. From a full-history checkout, also run `PYTHON=python3.15 sh run.sh round ancestry --all` to verify the actual public registrations, as CI does.

Use a new dated protocol for changes to a frozen input. Review code and parameters before releasing test labels. Keep failed runs and report negative findings. Confirm independent reproduction before replacing a generated result. See [reproduction](release.md) for the public evidence boundary.
