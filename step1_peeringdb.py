"""
Étape 1 – Identification des ASes candidats via PeeringDB
"""

import json
from collections import defaultdict

PEERINGDB_FILE = "PeeringDB/peeringdb_2_dump_2026_01_01.json"

# villes cibles et leur pays ISO
CITIES = {
    "NO": "Oslo",
    "CH": "Geneva",
    "AT": "Vienna",
}

# variante de noms de ville dans les donnée
CITY_NAMES = {
    "NO": ["oslo"],
    "CH": ["geneva", "genf", "genève"],
    "AT": ["vienna", "wien"],
}


def load_peeringdb(path: str):
    """on charge les fichiers dans un objet json"""
    with open(path) as f: return json.load(f)


def build_index(entries, key : str) -> dict:
    """construit un dictionnaire pour acodees rapide."""
    return {entry[key]: entry for entry in entries if key in entry}


def is_target_city(city: str, country: str) -> str | None:
    """retourn le code pays si la ville/pays correspond à une de nos cibles."""
    if country not in CITY_NAMES : return None
    city_lower = city.lower() if city else ""

    for variant in CITY_NAMES[country]:
        if variant in city_lower: return country
    return None


def find_candidate_ases(data : dict) -> dict:
    """
    Retourne un dict {country_code: {asn: info}} des ASes candidats par ville.
    Deux sources : présence physique (netfac) et IXPs locaux (netixlan).
    """
    facs = data["fac"]["data"]
    nets = data["net"]["data"]
    netfacs = data["netfac"]["data"]
    ixs = data["ix"]["data"]
    netixlans = data["netixlan"]["data"]

    # construction index rapide
    net_by_id = build_index(nets, "id")
    fac_by_id = build_index(facs, "id")
    ix_by_id  = build_index(ixs,  "id")
    
    # pour enregistrer les resultat en format code : asn
    candidates = {code: {} for code in CITIES}

    # presence physique via netfac
    # netfac.city et netfac.country indiquent où le réseau est présent
    for nf in netfacs:
        # on recupere le code  de la ville s'il fait partit de nos cibles
        code = is_target_city(nf.get("city", ""), nf.get("country", ""))
        if code is None: continue

        net = net_by_id.get(nf["net_id"])
        if net is None or net.get("status") != "ok": continue

        asn = net.get("asn")
        if not asn: continue
        if asn not in candidates[code]:
            candidates[code][asn] = {
                "asn": asn,
                "name": net.get("name", ""),
                "info_traffic": net.get("info_traffic", ""),
                "policy_general": net.get("policy_general", ""),
                "info_prefixes4": net.get("info_prefixes4", 0),
                "sources": set(),
            }
        candidates[code][asn]["sources"].add(f"netfac:{nf.get('city')}")

    # IXPs locaux via netixlan
    # trouver les IXPs dans nos villes
    target_ix_ids = {}  # ix_id -> country_code
    for ix in ixs:
        code = is_target_city(ix.get("city", ""), ix.get("country", ""))
        if code: target_ix_ids[ix["id"]] = code

    # pour chaque netixlan, verifier si l'IXP est dans une de nos villes
    for ni in netixlans:
        ix_id = ni.get("ix_id")
        if ix_id not in target_ix_ids: continue

        code = target_ix_ids[ix_id]
        net = net_by_id.get(ni.get("net_id"))
        if net is None or net.get("status") != "ok": continue

        asn = net.get("asn")
        if not asn: continue

        ix = ix_by_id.get(ix_id, {})
        if asn not in candidates[code]:
            candidates[code][asn] = {
                "asn": asn,
                "name": net.get("name", ""),
                "info_traffic": net.get("info_traffic", ""),
                "policy_general": net.get("policy_general", ""),
                "info_prefixes4": net.get("info_prefixes4", 0),
                "sources": set(),
            }
        candidates[code][asn]["sources"].add(f"IXP:{ix.get('name','?')}")

    return candidates


def print_result(candidates):
    traffic_order = [
        "100+ Tbps", "10+ Tbps", "1+ Tbps", "100+ Gbps",
        "10+ Gbps", "1+ Gbps", "100+ Mbps", "10+ Mbps",
        "1+ Mbps", "100+ Kbps",
    ]
    traffic_rank = {t: i for i, t in enumerate(traffic_order)}

    for code, city_name in CITIES.items():
        ases = list(candidates[code].values())

        # trier par trafic declaré du plus grand au plus petit
        ases.sort(key=lambda x: traffic_rank.get(x["info_traffic"], 999))

        print(f"\n{'='*60}")
        print(f"  {city_name} ({code})  —  {len(ases)} ASes candidats")
        print(f"{'='*60}")
        print(f"{'ASN':<10} {'Nom':<35} {'Trafic':<15} {'Politique':<15} {'Préfixes IPv4'}")
        print("-" * 100)
        for a in ases:
            sources_str = ", ".join(sorted(a["sources"]))
            print(
                f"AS{a['asn']:<9} {a['name'][:34]:<35} {a['info_traffic']:<15} "
                f"{a['policy_general']:<15} {a['info_prefixes4'] or 0:<10}"
            )
            print(f"{'':>10}  Sources: {sources_str}")


def save_results(candidates, output_file="candidates_per_city.json"):
    """ecrire les resultas dans un fichier json"""

    # convertir les sets en liste pour JSON
    res = {}
    for code, ases in candidates.items():
        res[CITIES[code]] = [
            {**info, "sources": sorted(info["sources"])}
            for info in ases.values()
        ]

    with open(output_file, "w") as f: json.dump(res, f, indent=2, ensure_ascii=False)
    print(f"\nResultat sauvegardé dans '{output_file}'")


if __name__ == "__main__":
    data = load_peeringdb(PEERINGDB_FILE)
    candidates = find_candidate_ases(data)
    print_result(candidates)
    save_results(candidates)
