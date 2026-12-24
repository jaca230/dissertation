PDF=main.pdf

all:
	cd src && latexmk -C -output-directory=../build main.tex
	cd src && latexmk -pdf -synctex=1 -interaction=nonstopmode -output-directory=../build main.tex

playground:
	./scripts/env/create_playground.sh

examples: playground
	MPLBACKEND=Agg $(MAKE) -C .artifacts all

clean:
	cd src && latexmk -C -output-directory=../build main.tex
	if [ -d .artifacts ]; then $(MAKE) -C .artifacts clean; fi
	rm -rf build
