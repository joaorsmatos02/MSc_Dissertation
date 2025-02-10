#!/bin/bash

# Check the operating system
if [[ "$(uname)" == "Linux" ]]; then
    PREFIX="sudo"
else
    PREFIX=""
fi

# Compile LaTeX in the current directory with sudo if needed
LATEXMK_COMMAND="$PREFIX latexmk -pdf main.tex -f"
$LATEXMK_COMMAND

# Create output directory if it doesn't exist
$PREFIX mkdir -p output

# Move all files that start with 'main' to the output directory, except main.tex
for file in main*; do
    if [ "$file" != "main.tex" ]; then
        $PREFIX mv "$file" output/
    fi
done
