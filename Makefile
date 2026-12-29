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

.PHONY: vscode
vscode:
	python scripts/env/install_vscode_extensions.py

.PHONY: index
index:
	python scripts/archive/context_index.py build

.PHONY: sync
sync:
	python scripts/archive/sync_all.py

.PHONY: semantic
semantic:
	python scripts/archive/context_index.py setup-model
	python scripts/archive/context_index.py build

.PHONY: github
github:
	python scripts/archive/sync_github.py
	python scripts/archive/context_index.py build

.PHONY: figures
figures:
	python scripts/figures/atar.py
	python scripts/figures/clocking.py
	python scripts/figures/history.py
	python scripts/figures/simulation.py
	python scripts/figures/measurement_strategy.py
	python scripts/figures/pioneer_goal.py
	python scripts/figures/daq_architecture.py
	python scripts/figures/daq_triggers.py

.PHONY: reading
reading:
	cd src && latexmk -pdf -synctex=1 -interaction=nonstopmode -output-directory=../build reading.tex

.PHONY: schedule
schedule:
	python scripts/schedule/generate.py

.PHONY: schedule-live
schedule-live:
	python -m scripts.schedule.serve
