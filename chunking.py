import csv
from pathlib import Path

from transformers import AutoTokenizer

data = Path(__file__).resolve().parent / "data"
pliki = sorted((data / "clean").glob("P*.txt"))
rozmiary = (128, 256, 512, 1024)

if not pliki:
    raise SystemExit("Najpierw uruchom clean_text.py. Brak plików w data/clean.")

tokenizer = AutoTokenizer.from_pretrained(
    "intfloat/multilingual-e5-base",
    use_fast=True,
)

folder_wynikowy = data / "chunks"
folder_wynikowy.mkdir(exist_ok=True)
fragmenty = {rozmiar: [] for rozmiar in rozmiary}

for plik in pliki:
    tekst = plik.read_text(encoding="utf-8").strip()
    if not tekst:
        print(f"Pominięto pusty plik: {plik.name}")
        continue

    # Pozycje tokenów w oryginalnym tekście pozwalają wyciąć
    # fragmenty z zachowaniem akapitów oraz list składników.
    pozycje = tokenizer(
        tekst,
        add_special_tokens=False,
        truncation=False,
        return_offsets_mapping=True,
        verbose=False,
    )["offset_mapping"]

    for rozmiar in rozmiary:
        for numer, start in enumerate(range(0, len(pozycje), rozmiar), start=1):
            koniec = min(start + rozmiar, len(pozycje))
            od_znaku = pozycje[start][0]
            do_znaku = pozycje[koniec - 1][1]

            fragmenty[rozmiar].append([
                plik.stem,
                f"{plik.stem}_{rozmiar}_{numer:03d}",
                rozmiar,
                koniec - start,
                tekst[od_znaku:do_znaku],
            ])

for rozmiar, wiersze in fragmenty.items():
    wynik = folder_wynikowy / f"chunks_{rozmiar}.csv"

    with wynik.open("w", encoding="utf-8-sig", newline="") as plik_csv:
        tabela = csv.writer(plik_csv, delimiter=";")
        tabela.writerow(["document_id", "chunk_id", "chunk_size", "token_count", "text"])
        tabela.writerows(wiersze)

    print(f"{wynik.name}: {len(wiersze)} fragmentów")