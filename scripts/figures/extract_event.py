"""Export the selected Geant4 event inside the PIONEER image (see simulation/README.md)."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import ROOT
import uproot


def transform(node):
    """Local to parent, converting ROOT geometry cm to Geant4 mm."""
    matrix = node.GetMatrix()
    result = np.eye(4)
    if matrix.IsRotation():
        result[:3, :3] = np.array([matrix.GetRotationMatrix()[i] for i in range(9)]).reshape(3, 3)
    result[:3, 3] = [10 * matrix.GetTranslation()[i] for i in range(3)]
    return result


def geometry():
    source = ROOT.TFile.Open("baseline_geometry.root")
    world = source.Get("PIONEER").GetTopVolume()
    crystals, planes, sensors = {}, [], []
    tracker = {}
    for node in world.GetNodes():
        if node.GetName().startswith("crystal_wrapping_"):
            crystal = node.GetDaughter(0)
            shape = crystal.GetVolume().GetShape()
            matrix = transform(node) @ transform(crystal)
            assert shape.GetNz() == 2
            ends = []
            for end in (0, 1):
                vertices = []
                for i in range(shape.GetNvert()):
                    local = [shape.GetXOffset(end) + shape.GetX(i) * shape.GetScale(end),
                             shape.GetYOffset(end) + shape.GetY(i) * shape.GetScale(end),
                             shape.GetZ(end)]
                    xyz = matrix @ np.array([*(10 * np.array(local)), 1])
                    vertices.append(xyz[:3].round(3).tolist())
                ends.append(vertices)
            crystals[crystal.GetNumber()] = ends
        if node.GetName().startswith("tracker_container_cyl"):
            shape = node.GetVolume().GetShape()
            tracker["radius"] = 10 * shape.GetRmax()
            tracker["length"] = 20 * shape.GetDZ()
            assert np.isclose(transform(node)[2, 3], -tracker["length"] / 2)
        if node.GetName().startswith("tracker_container_sph"):
            shape = node.GetVolume().GetShape()
            assert np.allclose(transform(node), np.eye(4))
            assert shape.GetTheta1() == 0 and shape.GetTheta2() == 90
            cap_radius = 10 * shape.GetRmax()
        if node.GetName().startswith("atar_container_box"):
            for layer in node.GetVolume().GetNodes():
                for sensor in layer.GetVolume().GetNodes():
                    if not sensor.GetName().startswith("atar_") or "_sensor_on_" not in sensor.GetName():
                        continue
                    matrix = transform(node) @ transform(layer) @ transform(sensor)
                    strips = [strip for strip in sensor.GetVolume().GetNodes()
                              if strip.GetName().startswith("atar_strip_")]
                    centers = np.array([(matrix @ transform(strip))[:3, 3] for strip in strips])
                    box = sensor.GetVolume().GetShape()
                    assert box.GetDX() == box.GetDY()
                    sensors.append([*matrix[:3, 3], 10 * box.GetDX()])
                    shape = strips[0].GetVolume().GetShape()
                    pitch = np.ptp(centers[:, 1]) / (len(strips) - 1)
                    planes.append([centers[0, 2], 20 * shape.GetDZ(), pitch, centers[0, 1]])
    assert len(planes) == 48
    assert len(crystals) == 311 and np.isclose(cap_radius, tracker["radius"])
    return dict(planes_mm=np.round(planes, 6).tolist(), crystals_mm=crystals,
                sensors_mm=np.round(sensors, 6).tolist(), tracker_mm=tracker)


def extract():
    tree = uproot.open("event.root")["sim"]
    # Entry order changes between threads. Select by event number, never by row.
    indices = np.flatnonzero(tree["info.event"].array(library="np") == 141)
    index, = indices.tolist()
    event = tree.arrays(["decay", "track", "calo", "atar"],
                        entry_start=index, entry_stop=index + 1)[0].to_list()
    pion, muon = event["decay"]
    assert [pion["motherPDGID"], muon["motherPDGID"]] == [211, -13]
    assert all(d["motherEnergy"] == 0 and 100000 <= d["volume"] < 104800
               for d in (pion, muon))
    positron = muon["daughterTID"][muon["daughterPDGID"].index(-11)]
    ids = [pion["motherTID"], muon["motherTID"], positron]
    tracks = {tr["trackID"]: tr for tr in event["track"]}
    assert [tracks[i]["parentID"] for i in ids] == [0, *ids[:2]]
    assert [tracks[i]["pdgid"] for i in ids] == [211, -13, -11]
    detector = geometry()
    crystals = detector["crystals_mm"]
    energy = defaultdict(float)
    calo = event["calo"]
    for crystal, deposit, tid in zip(calo["caloID"], calo["Edep"], calo["trackid"], strict=True):
        while tid and tid != positron:
            tid = tracks[tid]["parentID"]
        assert tid == positron and crystal in crystals
        energy[crystal] += deposit
    paths = {}
    for name, tid in zip(("pion", "muon", "positron"), ids):
        track = tracks[tid]
        points = np.array([[track["pre_" + k], *track["post_" + k]] for k in "xyz"]).T
        if name == "positron":
            entry = next(i for i, v in enumerate(track["volume"]) if v in crystals)
            assert track["volume"][entry] in energy
            points = points[:entry + 1]
        # Keep step order and remove only consecutive duplicates after rounding.
        points = points.round(3)
        paths[name] = points[np.r_[True, np.any(np.diff(points, axis=0), axis=1)]].tolist()
    for decay, first, second in zip((pion, muon), ("pion", "muon"), ("muon", "positron")):
        pos = [decay["pos" + k] for k in "XYZ"]
        assert np.allclose([paths[first][-1], paths[second][0]], pos, atol=0.001)
    return dict(event=141, seed=1152026, decay_ns=[d["time"] for d in (pion, muon)],
                xyz_mm=paths, edep_MeV=dict(energy), **detector)


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(json.dumps(extract(), separators=(",", ":")) + "\n")
