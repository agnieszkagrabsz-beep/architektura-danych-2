import csv
from pathlib import Path

import numpy as np

data = Path(__file__).resolve().parent / "data"

for rozmiar in (128, 256, 512, 1024):
    csv_path = data / "chunks" / f"chunks_{rozmiar}.csv"

    with csv_path.open(encoding="utf-8-sig", newline="") as plik:
        fragmenty = list(csv.DictReader(plik, delimiter=";"))

    id_csv = [wiersz["chunk_id"] for wiersz in fragmenty]
    dokumenty = {wiersz["document_id"] for wiersz in fragmenty}
    oczekiwane_dokumenty = {f"P{numer:03d}" for numer in range(1, 37)}

    komplet = dokumenty == oczekiwane_dokumenty
    print(f"\n{csv_path.name} | fragmenty: {len(id_csv)} | dokumenty: {len(dokumenty)}")
    if not komplet:
        print("  Sprawdź identyfikatory dokumentów. Oczekiwano P001–P036.")

    for model, wymiar in (("e5", 768), ("bge_m3", 1024)):
        npz_path = data / "embeddings" / f"{model}_{rozmiar}.npz"

        if not npz_path.is_file():
            print(f"  BRAK: {npz_path.name}")
            continue

        with np.load(npz_path) as zapis:
            wektory = zapis["embeddings"]
            id_wektorow = zapis["chunk_ids"].tolist()

        zgodne_id = id_wektorow == id_csv and len(set(id_csv)) == len(id_csv)
        zgodny_ksztalt = wektory.shape == (len(id_csv), wymiar)
        status = "OK" if komplet and zgodne_id and zgodny_ksztalt else "SPRAWDŹ"

        print(
            f"  {status} | {npz_path.name} | kształt: {wektory.shape}"
            f" | zgodne ID: {'tak' if zgodne_id else 'nie'}"
        )