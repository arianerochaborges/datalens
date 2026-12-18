import csv
import random
from pathlib import Path

rng = random.Random(71)
rows = []
for i in range(1200):
    name = (
        rng.choice("Ana Bruno Carla Daniel Helena João Lucas Maria Sofia Pedro".split())
        + " "
        + rng.choice("Lima Castro Rocha Alves Silva Martins Costa".split())
    )
    row = [
        f"PED-{10001 + i}",
        name,
        f"cliente{i}@example.com",
        rng.choice(["São Paulo", "Recife", "Curitiba", "Salvador", "Rio de Janeiro"]),
        rng.choice(["Eletrônicos", "Casa", "Moda", "Esporte"]),
        f"{1 + i % 28:02}/{1 + i // 110:02}/2026",
        str(round(rng.uniform(60, 900), 2)) if i != 100 else "35000",
        rng.choice(["Entregue", "Pendente", "Enviado"]),
    ]
    for j, (missing, spaces, invalid) in enumerate(
        [
            (0, 0, 0),
            (21, 19, 0),
            (56, 12, 24),
            (37, 26, 0),
            (12, 17, 0),
            (17, 7, 12),
            (27, 6, 15),
            (11, 10, 0),
        ]
    ):
        n = rng.randrange(1200)
        if n < missing:
            row[j] = ""
        elif n < missing + spaces:
            row[j] += " "
        elif n < missing + spaces + invalid:
            row[j] = ["", "", "contato", "", "", "31/02/2026", "n/d", ""][j]
    rows.append(row)
rows.extend(rng.sample(rows, 50))
with Path(__file__).with_name("vendas.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        [
            "Pedido",
            "Cliente",
            "E-mail",
            "Cidade",
            "Categoria",
            "Data",
            "Valor",
            "Status",
        ]
    )
    writer.writerows(rows)
