#!/bin/bash

mkdir -p output
latexmk -pdf beamer.tex -f -output-directory=output