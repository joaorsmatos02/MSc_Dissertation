#!/bin/bash

mkdir -p output
latexmk -pdf main.tex -f -output-directory=output
