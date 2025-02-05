#!/bin/bash

# Check the operating system
if [[ "$(uname)" == "Linux" ]]; then
    LATEXMK_COMMAND="sudo latexmk -pdf Presentation/beamer.tex -f"
else
    LATEXMK_COMMAND="latexmk -pdf Presentation/beamer.tex -f"
fi

# Compile LaTeX in the current directory
$LATEXMK_COMMAND

# Create output directory if it doesn't exist
mkdir -p Presentation/output

# Move all files that start with 'beamer' to the output directory, except beamer.tex
for file in beamer*; do
    if [ "$file" != "beamer.tex" ]; then
        mv "$file" Presentation/output/
    fi
done
