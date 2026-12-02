# Deployment

## Build

Use Python 3.12 or 3.13 and build from a clean checkout:

```bash
python -m pip install --upgrade pip build
python -m build
```

The artifacts are written to `dist/`:

- `branddrive_python_sdk-0.1.0-py3-none-any.whl`
- `branddrive_python_sdk-0.1.0.tar.gz`

Inspect and test the artifact before publishing:

```bash
python -m pip install --force-reinstall dist/*.whl
python -m pytest
python -c "from branddrive import BrandDriveClient; print(BrandDriveClient)"
```

## Environment

Provide these variables in the deployment environment:

| Variable | Required | Description |
| --- | --- | --- |
| `BRANDDRIVE_API_KEY` | Yes | Bearer API key |
| `BRANDDRIVE_BASE_URL` | Yes | BrandDrive API base URL |

Do not place real credentials in source control, images, or package metadata.
Use the platform secret manager and ensure network egress can reach the API base
URL.

## Publishing

With a PyPI-compatible publishing credential, publish the previously built
artifacts rather than rebuilding a second time:

```bash
python -m pip install --upgrade twine
python -m twine check dist/*
python -m twine upload dist/*
```

## Release checklist

1. Run the complete test suite.
2. Build and run `twine check` on both distributions.
3. Verify the wheel's public imports in an isolated virtual environment.
4. Confirm the target API base URL and secret configuration.
5. Tag the release and publish the artifacts.
