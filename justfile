# Afterward brand task runner

# List available recipes
default:
    @just --list

# Run local dev server for the landing page and brand kit
dev port="8000":
    @echo "Landing page: http://127.0.0.1:{{port}}/landing/"
    @echo "Brand kit:    http://127.0.0.1:{{port}}/brand-kit.html"
    python3 -m http.server {{port}} --bind 127.0.0.1

# Regenerate SVGs and design tokens
build:
    python3 scripts/build.py

# Regenerate SVGs, tokens, PNGs, and favicon.ico
build-png:
    python3 scripts/build.py --png
