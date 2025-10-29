.PHONY: all clean

all: extended_abstract.pdf

extended_abstract.pdf: extended_abstract.tex
	@echo "Compiling Thesis Extended Abstract..."
	mkdir -p output
	latexmk -pdf extended_abstract.tex -f -output-directory=output

clean:
	@echo "Cleaning Thesis Extended Abstract files..."
	rm -rf output