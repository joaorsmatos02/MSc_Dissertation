.PHONY: all clean spine

all: main.pdf

main.pdf: main.tex
	@echo "Compiling Thesis..."
	mkdir -p output
	latexmk -pdf -f -output-directory=output main.tex

spine: main.pdf
	pdflatex -output-directory=output "\def\ENABLESPINE{} \input{main.tex}"

clean:
	@echo "Cleaning Thesis files..."
	rm -rf output
