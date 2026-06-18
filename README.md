# Apple Feature Availability — Europe

Shareable reference matrix for Apple hardware, software, and services across 15 managed European markets.

**Live site (after GitHub Pages is enabled):**  
`https://<your-github-username>.github.io/apple-feature-availability-europe/`

All data is derived from public Apple feature-availability pages — safe to publish as a **public** repository.

## Update workflow

1. Edit `apple_feature_availability_europe_verified.csv`
2. Edit `apple_feature_availability_changelog.json` (optional release notes)
3. Run `python3 build_html.py`
4. Commit and push to `main` — GitHub Actions rebuilds and publishes Pages automatically

## Local preview

```bash
python3 build_html.py
open apple_feature_availability_europe.html
```

## GitHub Pages setup (one-time)

1. Create a new **public** repository on GitHub named `apple-feature-availability-europe`
2. Push this folder to `main`
3. In the repo: **Settings → Pages → Build and deployment → Source: GitHub Actions**
4. After the first workflow run, open the URL shown under **Settings → Pages**

## Files

| File | Purpose |
|------|---------|
| `apple_feature_availability_europe_verified.csv` | Source data |
| `apple_feature_availability_changelog.json` | Release notes |
| `build_html.py` | Offline rebuild script |
| `docs/index.html` | Published GitHub Pages entry (generated) |
