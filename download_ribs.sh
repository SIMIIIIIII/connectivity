#!/bin/bash
# Script de téléchargement des BGP RIB dumps (RIPE RIS)
# Généré par step2_vps_rrc.py

mkdir -p BGP_RIBs
cd BGP_RIBs

wget -c 'https://data.ris.ripe.net/rrc01/2026.01/bview.20260101.0000.gz' -O 'rrc01-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc04/2026.01/bview.20260101.0000.gz' -O 'rrc04-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc05/2026.01/bview.20260101.0000.gz' -O 'rrc05-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc12/2026.01/bview.20260101.0000.gz' -O 'rrc12-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc13/2026.01/bview.20260101.0000.gz' -O 'rrc13-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc20/2026.01/bview.20260101.0000.gz' -O 'rrc20-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc21/2026.01/bview.20260101.0000.gz' -O 'rrc21-bview.20260101.0000.gz'
wget -c 'https://data.ris.ripe.net/rrc25/2026.01/bview.20260101.0000.gz' -O 'rrc25-bview.20260101.0000.gz'
