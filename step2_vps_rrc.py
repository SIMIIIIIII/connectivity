"""
Étape 2 – Identification des VPs et RRC d'intérêt
"""

import re

VPS_FILE = "vps.txt"
VP_COLLECTOR_FILE = "vp-to-collector.txt"

# Pays cibles code ISO 2 lettres
TARGET_COUNTRIES = {"NO": "Oslo", "CH": "Geneva", "AT": "Vienna"}

# on parse le fichier vps.txt
# format : bgp - <IP> AS<ASN> [<COUNTRY>] <NAME> | source: ris
VP_PATTERN = re.compile(
    r"bgp\s+-\s+(?P<ip>[\d\.]+)\s+AS(?P<asn>\d+)\s+\[(?P<country>[A-Z]{2})\]\s*(?P<name>.*?)\s*\|\s*source:\s*ris"
)

def parse_vps(filepath : str) -> list[dict]:
    """retourn une liste de dicts {ip, asn, country, name} pour les VPs cibles."""
    vps = []
    with open(filepath) as f:
        for line in f:
            m = VP_PATTERN.match(line.strip())
            if m and m.group("country") in TARGET_COUNTRIES:
                vps.append({
                    "ip": m.group("ip"),
                    "asn": int(m.group("asn")),
                    "country": m.group("country"),
                    "name": m.group("name").strip(),
                    "city": TARGET_COUNTRIES[m.group("country")],
                })
    return vps


# on parse le fichier vp-to-collector.txt
# format : <ASN> <rrcXX-bview.YYYYMMDD.HHMM.gz> [<rrcYY-bview...> ...]

def parse_vp_to_collector(filepath) -> dict:
    """retourn un dict {asn: [rrc_filename, ...]}."""
    res = {}
    with open(filepath) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 2: continue

            try: asn = int(parts[0])
            except ValueError: continue

            res[asn] = parts[1:]
    return res


# construction de l'URL de téléchargement RIPE RIS
# nom de fichier : rrc03-bview.20260101.0000.gz
# URL pattern   : https://data.ris.ripe.net/rrc03/2026.01/bview.20260101.0000.gz

RRC_PATTERN = re.compile(r"(rrc\d+)-bview\.(\d{4})(\d{2})(\d{2})\.(\d{4})\.gz")

def filename_to_url(filename : str) -> str | None:
    m = RRC_PATTERN.match(filename)
    if not m: return None
    rrc, year, month, day, hhmm = m.groups()
    return f"https://data.ris.ripe.net/{rrc}/{year}.{month}/bview.{year}{month}{day}.{hhmm}.gz"


def main() -> dict[str, list]:
    # VPs dans nos pays cibles
    vps = parse_vps(VPS_FILE)
    print(f"VPs trouvés dans les pays cibles : {len(vps)}\n")

    by_city = {}
    for vp in vps: by_city.setdefault(vp["city"], []).append(vp)

    for city, city_vps in sorted(by_city.items()):
        print(f"  {city} ({city_vps[0]['country']}) — {len(city_vps)} VP(s):")
        for vp in city_vps: print(f"    IP={vp['ip']}  ASN={vp['asn']}  Nom={vp['name']}")

    # Mapping ASN vers RRC dumps
    vp_to_collector = parse_vp_to_collector(VP_COLLECTOR_FILE)

    print("\n=== RRC dumps necessaires par VP ===\n")
    all_rrc_files = set()
    vps_without_collector = []

    for vp in vps:
        rrc_files = vp_to_collector.get(vp["asn"])
        if rrc_files:
            all_rrc_files.update(rrc_files)
            print(f"  AS{vp['asn']} ({vp['city']}) -> {', '.join(rrc_files)}")
        else: vps_without_collector.append(vp)

    if vps_without_collector:
        print(f"\n  [!] {len(vps_without_collector)} VP(s) sans collecteur associé :")
        for vp in vps_without_collector:
            print(f"      AS{vp['asn']} ({vp['city']}) {vp['name']}")

    # liste dedupliquée des fichiers à télécharger
    print(f"\n=== {len(all_rrc_files)} fichier(s) RIB uniques à télécharger ===\n")
    sorted_files = sorted(all_rrc_files)
    for file_name in sorted_files:
        url = filename_to_url(file_name)
        print(f"  {file_name}")
        if url: print(f"    -> {url}")

    # génération d'un script bash pour téléchargement automatique
    script_path = "download_ribs.sh"
    with open(script_path, "w") as f:
        f.write("#!/bin/bash\n")
        f.write("# Script de téléchargement des BGP RIB dumps (RIPE RIS)\n")
        f.write("# Généré par step2_vps_rrc.py\n\n")
        f.write("mkdir -p BGP_RIBs\n")
        f.write("cd BGP_RIBs\n\n")
        for file_name in sorted_files:
            url = filename_to_url(file_name)
            if url: f.write(f"wget -c '{url}' -O '{file_name}'\n")
    print(f"\nScript de téléchargement généré : {script_path}")

    # Résumé structuré
    print("\n=== Résumé ===")
    print(f"  VPs d'intérêt   : {len(vps)}")
    print(f"  RRC uniques     : {len(all_rrc_files)}")
    rrc_names = sorted({RRC_PATTERN.match(f).group(1) for f in all_rrc_files if RRC_PATTERN.match(f)})
    print(f"  Collecteurs     : {', '.join(rrc_names)}")
    
    return {
        "vps": vps,
        "rrc_files": sorted_files,
    }


if __name__ == "__main__":
    main()