from pathlib import Path
from xml.etree import ElementTree as ET

from kitforge.extract.pitched_slicer import PitchedShot
from kitforge.extract.slicer import OneShot
from kitforge.package.decentsampler_writer import write_drum_dspreset, write_pitched_dspreset
from kitforge.package.sfz_writer import write_drum_sfz, write_pitched_sfz


def _region_lines(path: Path) -> list[str]:
    return [l for l in path.read_text().splitlines() if l.startswith("<region>")]


def test_drum_sfz_sample_path_is_last_so_spaces_survive(tmp_path):
    kit = tmp_path / "My Song kit"
    kit.mkdir()
    shots = [OneShot(kit / "kick 1.wav", "kick"), OneShot(kit / "kick 2.wav", "kick", rr_index=1)]
    out = kit / "kit.sfz"
    write_drum_sfz(shots, out)
    regions = _region_lines(out)
    assert len(regions) == 2
    assert regions[0].endswith("sample=kick 1.wav")
    assert regions[1].endswith("sample=kick 2.wav")
    assert "seq_position=2 seq_length=2" in regions[1]


def test_drum_sfz_hihat_choke_group(tmp_path):
    out = tmp_path / "kit.sfz"
    write_drum_sfz([OneShot(tmp_path / "hh.wav", "hihat")], out)
    assert "group=1 off_by=1 off_mode=fast" in out.read_text()


def test_pitched_sfz_region_fields_and_trailing_sample(tmp_path):
    shot = PitchedShot(tmp_path / "bass C2.wav", 36, 30, 40, ampeg_attack=0.01,
                       ampeg_sustain=80.0, loop_start=100, loop_end=900)
    out = tmp_path / "bass.sfz"
    write_pitched_sfz([shot], out)
    (region,) = _region_lines(out)
    assert "lokey=30 hikey=40 pitch_keycenter=36" in region
    assert "ampeg_attack=0.010" in region and "ampeg_sustain=80.0" in region
    assert "loop_mode=loop_continuous loop_start=100 loop_end=900" in region
    assert region.endswith("sample=bass C2.wav")


def test_drum_dspreset_is_valid_xml_with_round_robin(tmp_path):
    shots = [OneShot(tmp_path / "s1.wav", "snare"), OneShot(tmp_path / "s2.wav", "snare", rr_index=1)]
    out = tmp_path / "kit.dspreset"
    write_drum_dspreset(shots, out)
    root = ET.parse(out).getroot()
    group = root.find("groups/group")
    assert group.get("seqMode") == "round_robin"
    assert [s.get("seqPosition") for s in group.findall("sample")] == ["1", "2"]
    assert {s.get("rootNote") for s in group.findall("sample")} == {"38"}


def test_pitched_dspreset_scales_sustain_to_unit_range(tmp_path):
    shot = PitchedShot(tmp_path / "n.wav", 40, 38, 42, ampeg_sustain=50.0)
    out = tmp_path / "p.dspreset"
    write_pitched_dspreset([shot], out)
    group = ET.parse(out).getroot().find("groups/group")
    assert group.get("sustain") == "0.500"
