.PHONY: all clean

all: main.pdf

main.pdf: main.tex
	@echo "Compiling PIC..."
	mkdir -p output
	latexmk -pdf main.tex -f -output-directory=output

clean:
	@echo "Cleaning PIC files..."
	rm -rf output
