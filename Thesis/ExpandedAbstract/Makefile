.PHONY: all clean

all: expanded_abstract.pdf

expanded_abstract.pdf: expanded_abstract.tex
	@echo "Compiling Thesis Expanded Abstract..."
	mkdir -p output
	latexmk -pdf expanded_abstract.tex -f -output-directory=output

clean:
	@echo "Cleaning Thesis Expanded Abstract files..."
	rm -rf output