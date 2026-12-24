#!/usr/bin/env bash
# Build, check or preview the site in Docker, with the versions GitHub Pages uses.
#   _tools/site.sh build     build into _site/
#   _tools/site.sh check     build, then run _tools/check_site.py (use before every commit)
#   _tools/site.sh preview   serve on http://localhost:4000 until Ctrl-C (PORT=... to change)
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD

if [ ! -e _data/data_playground_data/GOOGLE_WORKSPACE_BLOG.json ]; then
  echo "The data submodule is missing. Run: git submodule update --init --depth 1" >&2
  exit 1
fi

# The tag follows the files that define the image, so it is rebuilt only when they change.
tag=$(cat _tools/Dockerfile Gemfile Gemfile.lock | sha256sum | cut -c1-12)
image=data-playground-site:$tag
if ! docker image inspect "$image" >/dev/null 2>&1; then
  echo "Building the Docker image (first run only, takes a few minutes)..."
  docker build -q -t "$image" -f _tools/Dockerfile . >/dev/null
fi

run=(docker run --rm --init -u "$(id -u):$(id -g)" -v "$root:/site:ro")

build() {
  mkdir -p _site
  "${run[@]}" -v "$root/_site:/out" "$image" bundle exec jekyll build -d /out
}

case "${1:-}" in
  build) build ;;
  check) build && python3 _tools/check_site.py ;;
  preview)
    port=${PORT:-4000}
    echo "Preview: http://localhost:$port"
    exec "${run[@]}" -p "127.0.0.1:$port:4000" "$image" \
      bundle exec jekyll serve -H 0.0.0.0 -P 4000 -d /tmp/_site ;;
  *) sed -n '2,5p' "$0"; exit 2 ;;
esac
