#!/bin/bash

# Check the operating system
if [[ "$(uname)" == "Linux" ]]; then
    PREFIX="sudo"
else
    PREFIX=""
fi

# Compile LaTeX in the current directory with sudo if needed
LATEXMK_COMMAND="$PREFIX latexmk -pdf Presentation/beamer.tex -f"
$LATEXMK_COMMAND

# Create output directory if it doesn't exist
$PREFIX mkdir -p Presentation/output

# Move all files that start with 'main' to the output directory, except main.tex
for file in beamer*; do
    $PREFIX mv "$file" Presentation/output/
done

