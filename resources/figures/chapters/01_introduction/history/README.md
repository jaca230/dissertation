# Measurement history figure sources

The two PNGs reproduce Fig. 1 from each paper at 600 dpi. The printed
page numbers are 247 in [Fazzini et al.](https://doi.org/10.1103/PhysRevLett.1.247)
and 250 in [Impeduglia et al.](https://doi.org/10.1103/PhysRevLett.1.249).
Only the figure regions are included. The normal build reads these PNGs.

To repeat the extraction from the same local scans, run from the project root.

```bash
dir=resources/figures/chapters/01_introduction/history
pdftoppm -r 600 -singlefile -gray -png -x 2560 -y 4205 -W 1885 -H 1595 .context/papers/fazzini1958.pdf "$dir/fazzini1958-fig1"
pdftoppm -r 600 -f 2 -singlefile -gray -png -x 530 -y 3275 -W 1850 -H 2355 .context/papers/impeduglia1958.pdf "$dir/impeduglia1958-fig1"
python scripts/figures/history.py
```

## Calorimeter comparisons

The TINA and Bern–PSI drawings are reproduced from Figs. 1 and 2 on
[page 6 of Počanić, Frlež and van der Schaaf (2014)](https://arxiv.org/pdf/1407.2865#page=6).
The PEN drawing is their [Fig. 3 on page 8](https://arxiv.org/pdf/1407.2865#page=8)
and shows the 2009 configuration. The PIENU drawing is Fig. 1 on p. 39 of
[Aguilar-Arevalo et al. (2015)](https://pienu.triumf.ca/publications/publications/nim_det.pdf/at_download/file#page=2).
The event paths in the right column are illustrative.

Save the linked PDFs as 1407.2865.pdf and nim.pdf in a temporary directory.
Set `papers` to that directory and run from the repository root.

```bash
dir=resources/figures/chapters/01_introduction/history
pdftoppm -r 600 -f 6 -singlefile -png -x 1160 -y 715 -W 2280 -H 1730 "$papers/1407.2865.pdf" "$dir/pocanic2014-fig1"
pdftoppm -r 600 -f 6 -singlefile -png -x 1160 -y 4050 -W 2280 -H 1780 "$papers/1407.2865.pdf" "$dir/pocanic2014-fig2"
pdftoppm -r 600 -f 8 -singlefile -png -x 580 -y 710 -W 3760 -H 2330 "$papers/1407.2865.pdf" "$dir/pocanic2014-fig3"
pdftoppm -r 600 -f 2 -singlefile -png -x 350 -y 460 -W 2110 -H 1760 "$papers/nim.pdf" "$dir/pienu2015-fig1"
python scripts/figures/history.py
```

## Appendix A source images

The October 1947 plate is Fig. 1 on p. 454 of
[Lattes, Occhialini and Powell](https://doi.org/10.1038/160453a0).
The JPEG is the scan reproduced on p. 42 of Cahn and Goldhaber,
*The Experimental Foundations of Particle Physics*, embedded on
[slide 20 of J. R. Torres de Mello Neto's 2018 CERN lecture](https://indico.cern.ch/event/664935/contributions/3097730/attachments/1712470/2761282/JoaoMelloNeto_Auger.pdf#page=20).
It illustrates the follow-up observations. The initial report appeared in May.

The two apparatus images are Figs. 1 and 2 on pp. 401 and 402 of
[Fidecaro (2015)](https://indico.cern.ch/event/1233143/contributions/5188217/attachments/2569372/4430234/Fidecar_The_dicoveries_of_rare_pion_decays.pdf#page=5),
which credits Lokanathan and Steinberger (1955) and Anderson and Lattes (1957).
With these two PDFs saved as lecture.pdf and fidecaro.pdf, use Poppler
from the project root to extract the embedded images.

~~~bash
dir=resources/figures/chapters/01_introduction/history
tmp=$(mktemp -d)
pdfimages -f 20 -l 20 -j lecture.pdf "$tmp/plate"
pdfimages -f 5 -l 6 -png fidecaro.pdf "$tmp/apparatus"
cp "$tmp/plate-000.jpg" "$dir/lattes1947-fig1.jpg"
cp "$tmp/apparatus-008.png" "$dir/nevis1955.png"
cp "$tmp/apparatus-017.png" "$dir/chicago1957.png"
python scripts/figures/history.py
~~~

## Cobalt-60 parity experiment

The cryostat drawing is Fig. 1 on p. 1413 of
[Wu et al. (1957)](https://doi.org/10.1103/PhysRev.105.1413).
The sketches illustrate the direction of the asymmetry in Fig. 2.
With the [paper scan](https://wwwusers.ts.infn.it/~candelis/IFNS/MmeWu.pdf)
saved as MmeWu.pdf, extract the apparatus and regenerate the comparison.

~~~bash
dir=resources/figures/chapters/01_introduction/history
pdftoppm -r 400 -f 1 -singlefile -gray -png -x 1770 -y 2440 -W 1110 -H 1490 MmeWu.pdf "$dir/wu1957-fig1"
python scripts/figures/history.py
~~~
