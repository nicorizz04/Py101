import time
import pandas as pd
from tabulate import tabulate

from steam import resolve_steam_id, get_cs2_inventory
from prices import get_price


def main():
    url = input("Introdu linkul profilului Steam: ").strip()

    try:
        print("\n[1/3] Rezolv Steam ID...")
        steam_id = resolve_steam_id(url)
        print(f"      SteamID64: {steam_id}")

        print("[2/3] Descarc inventarul CS2...")
        items = get_cs2_inventory(steam_id)
        print(f"      {len(items)} iteme gasit(e).")

        items_grupate = {}

        for item in items:
            nume = item["name"]

            if nume not in items_grupate:
                items_grupate[nume] = {
                    "name": item["name"],
                    "type": item["type"],
                    "amount": item["amount"]
                }
            else:
                items_grupate[nume]["amount"] += item["amount"]

        items = list(items_grupate.values())

        print(f"      {len(items)} iteme unice dupa grupare.")

        decizie = input("\n Cum doresti sa fie sortate?(Nume/Pret/Cantitate/Implicit): ").strip().lower()

        print("[3/3] Descarc preturi de pe Steam...\n")

        rows = []
        total = 0.0

        for i, item in enumerate(items):
            price = get_price(item["name"])

            value = 0
            if price is not None:
                value = price * item["amount"]
                total += value

            rows.append({
                "Nume": item["name"],
                "Tip": item["type"],
                "Cantitate": item["amount"],
                "Pret numeric": price if price is not None else 0,
                "Valoare totala per item ($)": f"{value:.2f}" if price is not None else "N/A",
            })

            if price is not None:
                print(f"[{i + 1}/{len(items)}] {item['name']} -> {price:.2f}€")
            else:
                print(f"[{i + 1}/{len(items)}] {item['name']} -> N/A")

            time.sleep(2.5)

        if decizie == "nume":
            rows.sort(key=lambda x: x["Nume"])
        elif decizie == "pret":
            rows.sort(key=lambda x: x["Pret numeric"], reverse=True)
        elif decizie == "cantitate":
            rows.sort(key=lambda x: x["Cantitate"], reverse=True)
        elif decizie == "implicit":
            pass
        else:
            print("Optiune invalida. Se vor sorta implicit.")

        print("\nInventar:")
        print(tabulate(rows, headers="keys", tablefmt="grid"))

        print(f"\nValoare totala estimata: {total:.2f}€")

        rows.append({
            "Valoare totala ($)": f"{total:.2f}" if price is not None else "N/A",
        })
        df = pd.DataFrame(rows)
        df.to_csv("inventar_cs2.csv", index=False, encoding="utf-8-sig")

        print("\nFisier salvat: inventar_cs2.csv")

    except Exception as e:
        print("\nA aparut o eroare:")
        print(e)




if __name__ == "__main__":
    main()