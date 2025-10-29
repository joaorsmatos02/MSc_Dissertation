.PHONY: all clean

all: beamer.pdf

beamer.pdf: beamer.tex
	@echo "Compiling Thesis Presentation..."
	mkdir -p output
	latexmk -pdf beamer.tex -f -output-directory=output

clean:
	@echo "Cleaning Thesis Presentation files..."
	rm -rf output