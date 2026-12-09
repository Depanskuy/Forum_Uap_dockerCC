#!/bin/sh
set -e

SEED_DIR="${SEED_DIR:-/app/seed}"
DB_PATH="${DB_PATH:-/app/forum.db}"
UPLOAD_DIR="${UPLOAD_FOLDER:-/app/uploads}"

if [ ! -f "$DB_PATH" ] && [ -f "$SEED_DIR/forum.db" ]; then
    mkdir -p "$(dirname "$DB_PATH")"
    cp "$SEED_DIR/forum.db" "$DB_PATH"
    echo "[entrypoint] database di-seed dari $SEED_DIR/forum.db ke $DB_PATH"
fi

if [ ! -d "$UPLOAD_DIR" ] && [ -d "$SEED_DIR/uploads" ]; then
    mkdir -p "$(dirname "$UPLOAD_DIR")"
    cp -r "$SEED_DIR/uploads" "$UPLOAD_DIR"
    echo "[entrypoint] uploads di-seed dari $SEED_DIR/uploads ke $UPLOAD_DIR"
fi

mkdir -p "$UPLOAD_DIR"

exec "$@"
