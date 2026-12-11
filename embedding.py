import csv
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

data = Path(__file__).resolve().parent / "data"

#jeden model i jeden rozmiar fragmentu
wybrany_model = "bge_m3"
rozmiary = (1024,)

modele = {
    "e5": ("intfloat/multilingual-e5-base", "passage: ", 512),
    "bge_m3": ("BAAI/bge-m3", "", 8192),
}
nazwa_modelu, prefiks, limit = modele[wybrany_model]

folder_wynikowy = data / "embeddings"
folder_wynikowy.mkdir(exist_ok=True)

model = SentenceTransformer(nazwa_modelu, device="cpu")
model.max_seq_length = limit

for rozmiar in rozmiary:
    plik_csv = data / "chunks" / f"chunks_{rozmiar}.csv"

    with plik_csv.open(encoding="utf-8-sig", newline="") as plik:
        fragmenty = list(csv.DictReader(plik, delimiter=";"))

    if not fragmenty:
        raise SystemExit(f"Brak fragmentów w {plik_csv.name}.")

    teksty = [prefiks + fragment["text"] for fragment in fragmenty]
    identyfikatory = [fragment["chunk_id"] for fragment in fragmenty]

    # Liczymy tokeny na wejściu modelu przed obcięciem.
    tokeny = model.tokenizer(
        teksty, add_special_tokens=True, truncation=False, verbose=False
    )["input_ids"]
    dlugosci_wejscia = [len(sekwencja) for sekwencja in tokeny]

    wektory = model.encode(
        teksty,
        batch_size=1,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    wynik = folder_wynikowy / f"{wybrany_model}_{rozmiar}.npz"
    np.savez_compressed(
        wynik,
        chunk_ids=identyfikatory,
        embeddings=wektory,
        input_token_counts=dlugosci_wejscia,
    )

    liczba_obcietych = sum(dlugosc > limit for dlugosc in dlugosci_wejscia)
    print(f"Zapisano {wynik.name} | wektory: {wektory.shape}")
    print(f"Fragmenty przekraczające limit modelu: {liczba_obcietych}")