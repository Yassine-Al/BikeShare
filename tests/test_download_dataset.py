"""Archives fictives exclusivement temporaires ; aucun accès réseau."""

import hashlib
import io
import json
import zipfile

import pytest

from scripts import download_dataset as downloader


@pytest.fixture
def archive_contents():
    """Fournir des octets fictifs, avec fins de ligne à conserver."""
    header = ",".join(downloader.HOUR_COLUMNS).encode()
    return {"hour.csv": header+b"\r\n"+b",".join([b"1"]*17)+b"\r\n",
            "day.csv": b"instant,cnt\r\n1,2\r\n", "Readme.txt": b"Validation\r\n\xff\x00"}


def make_archive(path, contents):
    """Construire un ZIP de test non compressé, facilement contrôlable."""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in contents.items():
            archive.writestr(name, content)
    return path


def test_valid_zip(tmp_path, archive_contents):
    archive = make_archive(tmp_path/"valid.zip", archive_contents)
    assert downloader.inspect_archive(archive) == list(archive_contents)


def test_sha256_known_bytes(tmp_path):
    source = tmp_path/"known.bin"
    source.write_bytes(b"abc")
    assert downloader.sha256_file(source) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_invalid_archive(tmp_path):
    source = tmp_path/"invalid.zip"
    source.write_bytes(b"Ceci ne constitue pas un ZIP")
    with pytest.raises(ValueError, match="invalide"):
        downloader.inspect_archive(source)


def test_only_authorized_files_extracted(tmp_path, archive_contents):
    archive = make_archive(tmp_path/"extra.zip", {**archive_contents,"extra.txt":b"Ignore"})
    destination = tmp_path/"extracted"
    downloader.extract_expected(archive, destination)
    assert {p.name for p in destination.iterdir()} == set(downloader.EXPECTED_FILES)


@pytest.mark.parametrize("dangerous_name", ["../outside.txt", "/absolute.txt", "C:/outside.txt", "..\\outside.txt", "\\\\server\\share\\file"])
def test_dangerous_paths_rejected(tmp_path, archive_contents, dangerous_name):
    archive = make_archive(tmp_path/"dangerous.zip", {**archive_contents,dangerous_name:b"Danger"})
    destination = tmp_path/"extracted"
    with pytest.raises(ValueError, match="dangereux"):
        downloader.extract_expected(archive, destination)
    assert not destination.exists()


def test_missing_file_rejected(tmp_path, archive_contents):
    del archive_contents["day.csv"]
    archive = make_archive(tmp_path/"missing.zip", archive_contents)
    with pytest.raises(ValueError, match="manquants"):
        downloader.inspect_archive(archive)


def test_original_bytes_preserved(tmp_path, archive_contents):
    archive = make_archive(tmp_path/"bytes.zip", archive_contents)
    destination = tmp_path/"extracted"
    downloader.extract_expected(archive, destination)
    assert all((destination/name).read_bytes()==content for name,content in archive_contents.items())


def test_preexisting_different_file_preserved(tmp_path, archive_contents):
    archive = make_archive(tmp_path/"conflict.zip", archive_contents)
    destination = tmp_path/"extracted"; destination.mkdir()
    (destination/"day.csv").write_bytes(b"Ne pas remplacer")
    with pytest.raises(ValueError, match="préexistant"):
        downloader.extract_expected(archive, destination)
    assert (destination/"day.csv").read_bytes() == b"Ne pas remplacer"
    assert not (destination/"hour.csv").exists()


def test_crc_corruption_rejected(tmp_path, archive_contents):
    path = make_archive(tmp_path/"corrupt.zip", archive_contents)
    with zipfile.ZipFile(path) as archive:
        entry = archive.getinfo("Readme.txt")
        position = entry.header_offset+30+len(entry.filename.encode())+len(entry.extra)
    corrupted=bytearray(path.read_bytes()); corrupted[position] ^= 1
    path.write_bytes(corrupted)
    with pytest.raises((ValueError,zipfile.BadZipFile)):
        downloader.inspect_archive(path)


def test_second_execution_does_not_download(tmp_path, archive_contents, monkeypatch):
    payload=io.BytesIO()
    make_archive(payload, archive_contents)
    class Response(io.BytesIO):
        status=200
        def geturl(self): return downloader.DOWNLOAD_URL
    monkeypatch.setattr(downloader, "urlopen", lambda *args,**kwargs:Response(payload.getvalue()))
    first=downloader.acquire_dataset(tmp_path)
    raw=tmp_path/"data/raw"
    before={p.name:(p.read_bytes(),p.stat().st_mtime_ns) for p in raw.iterdir()}
    def forbid_network(*args,**kwargs):
        raise AssertionError("Téléchargement inutile")
    monkeypatch.setattr(downloader, "urlopen", forbid_network)
    assert downloader.acquire_dataset(tmp_path)==first
    assert before=={p.name:(p.read_bytes(),p.stat().st_mtime_ns) for p in raw.iterdir()}
    metadata=json.loads((raw/"dataset_metadata.json").read_text(encoding="utf-8"))
    assert metadata["files"]["hour.csv"]["observations"]==1
