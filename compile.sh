#!/bin/bash

# Compile LaTeX in the current directory (don't specify -jobname here)
latexmk -pdf main.tex -f

# Create output directory if it doesn't exist
mkdir -p output

# Move all files that start with 'main' to the output directory, except main.tex
for file in main*; do
    if [ "$file" != "main.tex" ]; then
        mv "$file" output/
    fi
done
