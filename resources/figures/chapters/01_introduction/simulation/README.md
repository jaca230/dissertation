# PIONEER event 141

Run `python scripts/figures/simulation.py` from the dissertation root.
The figure uses `event141.json` and needs no PIONEER installation.

The sample contains 200 Geant4 events from the baseline geometry and Gaussian
pion beam, with QGSP_BERT_EM4 and seed 1152026. Event 141 was selected for
two spatially distinct decays at rest in active silicon and a compact
downstream shower. This selection illustrates the topology and cannot
estimate its frequency. The display uses transport truth before digitization
or reconstruction.

The export stores global step coordinates rounded to 0.001 mm, the two
decay times in ns and energy deposited per crystal in MeV. The pion path starts at the beam source and the positron path ends at
the first crystal boundary. The overview panels use orthographic projections
with tracks drawn over the detector. The cutaway omits crystals centered
at negative x and draws the four struck crystals in front of their neighbors.
The tracker outline uses the outer radius and cylindrical length of its
container volumes. Sensor records give center coordinates and half-width
in mm. The close-ups crop the geometry. Silicon plane records give z,
thickness, projected y pitch and first strip center in mm. Zero pitch
means the segmentation runs along x. Each crystal has two lists of 3D
vertices in mm, one for each end. The transverse view projects the inner
faces of downstream crystals along z and converts mm to cm.

## Optional reproduction from source

Run the following in Bash from the dissertation root with Apptainer and
the four Git revisions available locally. The original image was PIONEER
2.1.3 x86_64, SHA-256
`ca5bbeea966251fbf2893bf7670bc3ba63b6ab3b42d1a8e61d22ff108cd1f0b1`.
The build uses the individual checkout revisions and leaves the working
trees untouched. The two extra CMake calls locate dependencies in the image.

```bash
set -eo pipefail
repo=$PWD
pioneer=${PIONEER_DIR:-$HOME/pioneer/PIONEER}
image=${PIONEER_SIF:-$HOME/.local/share/pioneer/containers/pioneer-x86_64.sif}
mkdir -p .artifacts
work=$(mktemp -d "$repo/.artifacts/event141.XXXXXXXX")
echo "$work"
cp scripts/figures/extract_event.py "$work/"
cd "$work"
mkdir src
cat > src/GIT_HASHES.txt <<'REVS'
PIONEER : c697b0a004284c3b4b1ad9c94ad05ccecc3b303f
shared : cc7ae1764654c85533336eddb91736937e1ca816
MonteCarlo : a8935d60ef4e46fd665f99f1c6038cd0ed784821
geometry : 0487f0b2a2e2fdb1804644f3a6a1dbcdc31e9da1
REVS
while read -r module separator rev; do
    if [[ $module == PIONEER ]]; then module=.; fi
    mkdir -p "src/$module"
    git -C "$pioneer/$module" archive "$rev" | tar -x -C "src/$module"
done < src/GIT_HASHES.txt
mkdir -p src/install
printf '%s\n' 'find_package(OpenSSL REQUIRED)' 'find_package(nlohmann_json REQUIRED)' > dependencies.cmake
cp src/prod/{baseline_geometry.json,config_beam_gaus.mac} .
sed -e 's|^#/output/SaveTrack |/output/SaveTrack |' \
    -e 's/baseline_geometry.gdml/baseline_geometry.root/' src/prod/config.mac > config.mac
sed 's/1000000/200/;s/all_sim/event/' src/prod/all.mac > events.mac

apptainer exec -e --bind "$work/src:/simulation,$work:/workdir" \
    --pwd /workdir "$image" bash <<'CONTAINER'
source /software/setup_container_env.sh
set -e
source /simulation/install/setenv.sh
cmake -S /simulation -B build -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=/simulation/install -DBUILD_MC=ON \
    -DCMAKE_PROJECT_PIONEER_ALL_INCLUDE=/workdir/dependencies.cmake
cmake --build build -j5 --target install
geometry-build baseline_geometry.json
G4Pioneer events.mac -s 1152026
python extract_event.py event141.json
CONTAINER
cmp event141.json "$repo/resources/figures/chapters/01_introduction/simulation/event141.json"
cd "$repo"
```

The extractor looks up `info.event` because Geant4 worker threads can write
entries out of order. It checks the decay chain, stop volumes, shared track
endpoints and ancestry of every calorimeter deposit. A second run with the
same seed and geometry produced an identical JSON export.
