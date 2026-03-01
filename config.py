"""
Centralized Configuration for the miRNA-Analysis pipeline.
"""
import os

# --- Default Target Definitions ---
DEFAULT_GENE_LIST = [
    "ERBB2", "BAK1", "ADAMTS4", "BCL2", "BCL2L2", "HK2", "IL6R", 
    "LIN28A", "MCL1", "MUC1", "PIK3CD", "RPS6KA1", "SGPL1", "SMO", 
    "STARD13", "TACSTD2", "TNF"
]

DEFAULT_SPECIES_LIST = [
    "Homo_sapiens", "Pan_paniscus", "Sus_scrofa", "Callithrix_jacchus", 
    "Equus_asinus", "Equus_caballus", "Felis_catus", "Ictidomys_tridecemlineatus", 
    "Bos_taurus", "Canis_lupus_familiaris", "Oryctolagus_cuniculus", "Ovis_aries", 
    "Dasypus_novemcinctus", "Heterocephalus_glaber_female", "Cavia_porcellus", 
    "Gallus_gallus", "Xenopus_tropicalis", "Macaca_mulatta", "Rattus_norvegicus", 
    "Capra_hircus", "Danio_rerio"
]

# --- Output Paths ---
OUTPUT_JSON = "analisi_geni_output.json"
FASTA_DIR = "fasta_output"
FASTA_CANONICALS_DIR = "fasta_canonicals_output"

# --- Filtering Thresholds ---
# Tolleranza per accettare un trascritto is_canonical diverso dall'umano
CANONICAL_TOLERANCE_BP = 550

# Differenza MAX consentita di lunghezza rispetto al trascritto umano (altrimenti scartato)
MAX_LENGTH_DIFF_BP = 1000

# --- Ensembl API Configuration ---
ENSEMBL_BASE_URL = "https://rest.ensembl.org"
API_PAUSE_SECONDS = 0.1  # Rate limiting delay
