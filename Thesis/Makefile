.PHONY: all clean

all: main.pdf

main.pdf: main.tex
	@echo "Compiling Thesis..."
	mkdir -p output
	latexmk -pdf main.tex -f -output-directory=output

clean:
	@echo "Cleaning Thesis files..."
	rm -rf output
