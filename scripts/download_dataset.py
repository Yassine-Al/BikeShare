"""Acquérir et vérifier les octets officiels UCI, sans prétraitement."""

import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import shutil
import stat
import sys
import tempfile
from urllib.error import URLError
from urllib.request import Request, urlopen
import zipfile


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTATION_URL = "https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset"
DOWNLOAD_URL = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
ARCHIVE_NAME = "bike-sharing-dataset.zip"
EXPECTED_FILES = ("hour.csv", "day.csv", "Readme.txt")
HOUR_COLUMNS = "instant,dteday,season,yr,mnth,hr,holiday,weekday,workingday,weathersit,temp,atemp,hum,windspeed,casual,registered,cnt".split(",")
TIMEOUT_SECONDS = 60
MAX_BYTES = 20 * 1024 * 1024


def sha256_file(path):
    """Calculer une empreinte locale sans charger tout le fichier en mémoire."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_archive(archive_path):
    """Valider ZIP, chemins, fichiers attendus et CRC avant toute extraction."""
    if not zipfile.is_zipfile(archive_path):
        raise ValueError("Archive ZIP invalide")
    with zipfile.ZipFile(archive_path) as archive:
        names = []
        for entry in archive.infolist():
            name = entry.filename
            normalized = name.replace("\\", "/")
            if (PureWindowsPath(name).drive or normalized.startswith("/")
                    or ".." in PurePosixPath(normalized).parts
                    or "\x00" in name or ":" in name
                    or stat.S_ISLNK(entry.external_attr >> 16)):
                raise ValueError(f"Chemin ZIP dangereux : {name!r}")
            if entry.file_size > MAX_BYTES or entry.flag_bits & 1:
                raise ValueError("Fichier ZIP trop volumineux ou chiffré")
            names.append(name)
        if len(names) != len(set(names)):
            raise ValueError("Entrées ZIP dupliquées")
        if sum(e.file_size for e in archive.infolist()) > MAX_BYTES:
            raise ValueError("Archive décompressée trop volumineuse")
        missing = set(EXPECTED_FILES) - set(names)
        if missing:
            raise ValueError(f"Fichiers attendus manquants : {sorted(missing)}")
        damaged = archive.testzip()
        if damaged:
            raise ValueError(f"Échec CRC : {damaged}")
        if any(archive.getinfo(name).file_size == 0 for name in EXPECTED_FILES):
            raise ValueError("Fichier attendu vide")
        return names


def extract_expected(archive_path, destination):
    """Extraire uniquement les trois noms autorisés en conservant leurs octets."""
    inspect_archive(archive_path)
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    # Lire et comparer tous les fichiers avant la première écriture.
    with zipfile.ZipFile(archive_path) as archive:
        contents = {name: archive.read(name) for name in EXPECTED_FILES}
    for name, content in contents.items():
        target = destination / name
        if target.is_symlink() or (target.exists() and target.read_bytes() != content):
            raise ValueError(f"Fichier préexistant différent : {name}")
    for name, content in contents.items():
        target = destination / name
        if not target.exists():
            with target.open("xb") as output:
                output.write(content)
    return [destination / name for name in EXPECTED_FILES]


def inspect_csv(path):
    """Compter les enregistrements et contrôler leur largeur, sans analyse métier."""
    with Path(path).open("r", encoding="utf-8", newline="") as source:
        reader = csv.reader(source, strict=True)
        columns = next(reader)
        observations = 0
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"Largeur CSV incohérente : {Path(path).name}")
            observations += 1
    if not observations:
        raise ValueError("CSV sans observation")
    if Path(path).name == "hour.csv" and columns != HOUR_COLUMNS:
        raise ValueError("En-tête hour.csv différent de la référence")
    return {"observations": observations, "column_count": len(columns), "columns": columns}


def file_inventory(raw_directory):
    """Comparer chaque fichier brut aux octets du ZIP et produire ses mesures."""
    archive_path = raw_directory / ARCHIVE_NAME
    members = inspect_archive(archive_path)
    inventory = {}
    with zipfile.ZipFile(archive_path) as archive:
        for name in (ARCHIVE_NAME, *EXPECTED_FILES):
            path = raw_directory / name
            if path.is_symlink() or path.stat().st_size == 0:
                raise ValueError(f"Fichier brut vide ou lien : {name}")
            if name in EXPECTED_FILES and path.read_bytes() != archive.read(name):
                raise ValueError(f"Octets extraits différents : {name}")
            item = {"path": f"data/raw/{name}", "size_bytes": path.stat().st_size,
                    "sha256": sha256_file(path)}
            if name.endswith(".csv"):
                item.update(inspect_csv(path))
            inventory[name] = item
    return inventory, members


def acquire_dataset(project_root=PROJECT_ROOT):
    """Télécharger une seule fois ; refuser tout remplacement de source divergente."""
    raw_directory = Path(project_root) / "data/raw"
    raw_directory.mkdir(parents=True, exist_ok=True)
    metadata_path = raw_directory / "dataset_metadata.json"
    archive_path = raw_directory / ARCHIVE_NAME
    if raw_directory.is_symlink() or archive_path.is_symlink() or metadata_path.is_symlink():
        raise ValueError("Lien symbolique interdit pour les sources")
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        inventory, members = file_inventory(raw_directory)
        if (metadata.get("download_url") != DOWNLOAD_URL
                or metadata.get("files") != inventory
                or metadata.get("archive_members") != members
                or metadata.get("integrity_status") != "PASS"
                or not metadata.get("downloaded_at_utc")):
            raise ValueError("Métadonnées existantes incohérentes ; aucun écrasement")
        print("Sources déjà validées : aucun téléchargement ni écrasement.")
        return metadata

    # Le dossier est supprimé automatiquement, y compris en cas d'erreur réseau.
    with tempfile.TemporaryDirectory(prefix=".download-", dir=raw_directory) as staging:
        staging = Path(staging)
        temporary_archive = staging / ARCHIVE_NAME
        request = Request(DOWNLOAD_URL, headers={"User-Agent": "BikeShare-Demand-AI/1.1"})
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            if response.status != 200 or response.geturl() != DOWNLOAD_URL:
                raise ValueError("Réponse ou redirection différente de la source HTTPS officielle")
            downloaded_at = datetime.now(timezone.utc).isoformat()
            total = 0
            with temporary_archive.open("xb") as output:
                while chunk := response.read(65536):
                    total += len(chunk)
                    if total > MAX_BYTES:
                        raise ValueError("Téléchargement trop volumineux")
                    output.write(chunk)
            network = {"http_status": response.status, "final_url": response.geturl(),
                       "ssl_verification": "default_enabled"}
        extract_expected(temporary_archive, staging)
        inventory, members = file_inventory(staging)
        # Vérifier tous les conflits avant de conserver les fichiers téléchargés.
        for name in (ARCHIVE_NAME, *EXPECTED_FILES):
            target = raw_directory / name
            if target.is_symlink() or (target.exists() and sha256_file(target) != inventory[name]["sha256"]):
                raise ValueError(f"Source préexistante différente : {name}")
        for name in (ARCHIVE_NAME, *EXPECTED_FILES):
            target = raw_directory / name
            if not target.exists():
                with (staging / name).open("rb") as source, target.open("xb") as output:
                    shutil.copyfileobj(source, output)
        metadata = {
            "dataset_name": "Bike Sharing Dataset", "uci_id": 275,
            "authors": ["Hadi Fanaee-T", "João Gama"],
            "attribution_note": "UCI cite Hadi Fanaee-T comme créateur ; le Readme et l'article associé citent aussi João Gama.",
            "doi": "10.24432/C5W894", "doi_url": "https://doi.org/10.24432/C5W894",
            "documentation_url": DOCUMENTATION_URL, "download_url": DOWNLOAD_URL,
            "license": {"identifier": "CC-BY-4.0", "name": "Creative Commons Attribution 4.0 International",
                        "url": "https://creativecommons.org/licenses/by/4.0/",
                        "verified_source": DOCUMENTATION_URL},
            "downloaded_at_utc": downloaded_at, "network": network,
            "archive_members": members, "files": inventory,
            "checksum_origin": "SHA-256 calculés localement ; aucune empreinte officielle fournie sur la page UCI consultée.",
            "integrity_status": "PASS", "crc_check": "PASS", "extracted_bytes_match_archive": True,
            "primary_dataset": "data/raw/hour.csv", "supplementary_dataset": "data/raw/day.csv",
            "uci_page_instances": 17389,
            "instance_count_note": "La page UCI affiche 17389 ; le Readme officiel annonce 17379 heures et 731 jours, conformément aux CSV. Écart de présentation UCI de 10 instances ; cause éditoriale précise non documentée. Aucun ajustement des observations.",
        }
        with metadata_path.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(metadata, output, ensure_ascii=False, indent=2)
            output.write("\n")
    print("Téléchargement officiel et vérification ZIP/CRC/octets : PASS")
    return metadata


def main():
    """Renvoyer un code non nul sans masquer une erreur de réseau ou d'intégrité."""
    try:
        metadata = acquire_dataset()
    except (OSError, URLError, ValueError, KeyError, StopIteration, zipfile.BadZipFile, RuntimeError) as error:
        print(f"Échec acquisition : {error}", file=sys.stderr)
        return 1
    for name, item in metadata["files"].items():
        print(f"{name}: {item['size_bytes']} octets ; SHA-256 {item['sha256']}")
        if "observations" in item:
            print(f"  {item['observations']} observations, {item['column_count']} colonnes")
    print("Colonnes hour.csv : " + ",".join(metadata["files"]["hour.csv"]["columns"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
