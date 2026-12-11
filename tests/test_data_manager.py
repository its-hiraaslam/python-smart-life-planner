from utils.data_manager import load_json, save_json


def test_roundtrip_and_dirs(tmp_path):
    p = tmp_path / "a" / "b.json"
    save_json(str(p), {"x": 1})
    assert load_json(str(p), None) == {"x": 1}


def test_missing_empty_corrupted(tmp_path):
    assert load_json(str(tmp_path / "no.json"), []) == []
    e = tmp_path / "e.json"
    e.write_text("")
    assert load_json(str(e), []) == []
    c = tmp_path / "c.json"
    c.write_text("{oops")
    assert load_json(str(c), {"d": 1}) == {"d": 1}


def test_overwrite_is_clean(tmp_path):
    p = str(tmp_path / "o.json")
    save_json(p, [1])
    save_json(p, [2])
    assert load_json(p, []) == [2]
