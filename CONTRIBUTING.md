# Contributing

1. Branch from `main`.
2. Run `uv sync --all-groups`, make the change and add a test.
3. Run the same checks as CI:

    ```sh
    uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
    uv run mkdocs build --strict
    ```

4. Update the docs and `CHANGELOG.md` in the same pull request.
5. Open a pull request. Merging to `main` publishes the site.

Tests must run offline. Downloaded imagery stays out of git.

Add a short record in `docs/decisions` for choices that are costly to reverse, such as a paid data source or a change of target. Keep old records and mark them superseded.

Fix the method before looking at results, and publish every result, including the ones that fail.

Releases follow [semantic versioning](https://semver.org/).
