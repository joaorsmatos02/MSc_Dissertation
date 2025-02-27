.PHONY: all clean

all: beamer.pdf

beamer.pdf: beamer.tex
	@echo "Compiling PIC Presentation..."
	mkdir -p output
	latexmk -pdf beamer.tex -f -output-directory=output

clean:
	@echo "Cleaning PIC Presentation files..."
	rm -rf output