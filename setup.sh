#!/bin/bash

TARGET_DIR="/usr/local/bin"

if [ -n "$1" ] && [ -d "$1" ]; then
  TARGET_DIR=$1
  echo "Using custom target directory: $TARGET_DIR"
else
  echo "Using default target directory: $TARGET_DIR"
fi

if [ -f "$TARGET_DIR/links" ]; then
  echo "Warning: 'links' already exists in $TARGET_DIR. It will be overwritten."
  sleep 3  # So that the user feels the warning...
  rm "$TARGET_DIR/links"
fi

cp ./main.py "$TARGET_DIR/links"
chmod +x "$TARGET_DIR/links"
echo "Installation complete. Run 'links --help' to ensure."
