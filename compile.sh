#!/bin/bash

# Check the operating system
if [[ "$(uname)" == "Linux" ]]; then
    LATEXMK_COMMAND="sudo latexmk -pdf main.tex -f"
else
    LATEXMK_COMMAND="latexmk -pdf main.tex -f"
fi

# Compile LaTeX in the current directory
$LATEXMK_COMMAND

# Create output directory if it doesn't exist
mkdir -p output

# Move all files that start with 'main' to the output directory, except main.tex
for file in main*; do
    if [ "$file" != "main.tex" ]; then
        mv "$file" output/
    fi
done
