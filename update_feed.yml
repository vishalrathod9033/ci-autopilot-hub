name: Update Live CI Pulse Feed

on:
  schedule:
    # Auto-runs every 6 hours, 24/7, zero secrets needed
    - cron: "0 */6 * * *"
  workflow_dispatch:

permissions:
  contents: write

concurrency:
  group: update-live-ci-feed
  cancel-in-progress: false

jobs:
  update:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Refresh live_feed.json
        run: python3 scripts/update_feed.py

      - name: Commit updated feed
        run: |
          if [ -n "$(git status --porcelain data/live_feed.json)" ]; then
            git config user.name "github-actions[bot]"
            git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
            git add data/live_feed.json
            git commit -m "chore: auto-update live CI feed [skip ci]"
            git push
          fi
