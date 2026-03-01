import argparse
import sys
import json
import time

import config
from core.api import EnsemblClient
from core.analyzer import TranscriptAnalyzer
from core.downloader import FastaDownloader
from core.aligner import MafftAligner

def run_json_analysis():
    print(f"--- Inizio Generazione JSON Analisi ---")
    client = EnsemblClient()
    analyzer = TranscriptAnalyzer()
    final_results = []
    
    for species in config.DEFAULT_SPECIES_LIST:
        for gene in config.DEFAULT_GENE_LIST:
            print(f"Analisi in corso per: {gene} ({species})")
            try:
                lookup_data = client.get_gene_lookup(species, gene)
                transcripts = analyzer.extract_transcripts(lookup_data)
                
                transcript_sequences = {}
                for t in transcripts:
                    t_id = t.get("id")
                    if t_id:
                        try:
                            # Bypass per velocizzare se non serve a sequence json, 
                            # ma tenuto per parità con codice legacy
                            seq_data = client.get_cdna_sequence(t_id)
                            transcript_sequences[t_id] = seq_data
                        except Exception as seq_err:
                            print(f"  [!] Impossibile ritrovare sequenza per {t_id}: {seq_err}")
                
                gene_structure = analyzer.build_json_ready_structure(lookup_data, transcript_sequences)
                final_results.append(gene_structure)
                
            except Exception as e:
                print(f"[!] Errore modulo {gene}: {e}")

    print(f"\nSalvataggio in '{config.OUTPUT_JSON}'...")
    with open(config.OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(final_results, f, indent=4, ensure_ascii=False)
        
def run_fasta_download(enforce_length_filter=True, output_dir=config.FASTA_DIR):
    downloader = FastaDownloader(output_dir=output_dir)
    downloader.download_genes(config.DEFAULT_GENE_LIST, config.DEFAULT_SPECIES_LIST, enforce_length_filter=enforce_length_filter)
    
def run_alignment(accurate_mode=False, input_dir=config.FASTA_DIR):
    aligner = MafftAligner(base_input_dir=input_dir)
    aligner.align_all(accurate_mode=accurate_mode)

def main():
    parser = argparse.ArgumentParser(description="miRNA-Analysis Unified Pipeline")
    parser.add_argument("--json", action="store_true", help="1. Generate JSON transcriptome summary")
    parser.add_argument("--download", action="store_true", help="2. Download filtered FASTA sequences")
    parser.add_argument("--download-canonicals", action="store_true", help="2b. Download ONLY canonical transcripts WITHOUT length filtering")
    parser.add_argument("--align", action="store_true", help="3. Align downloaded sequences using MAFFT")
    parser.add_argument("--align-accurate", action="store_true", help="3b. Align sequences using accurate MAFFT L-INS-i algorithm")
    parser.add_argument("--all", action="store_true", help="Execute the entire pipeline end-to-end")

    args = parser.parse_args()
    
    # Se nessun log passato, mostra banner help
    if not any(vars(args).values()):
        parser.print_help()
        sys.exit(0)

    if args.all or args.json:
        run_json_analysis()
        print("\n")
        
    if args.all or args.download or args.download_canonicals:
        enforce = not args.download_canonicals
        out_dir = config.FASTA_CANONICALS_DIR if args.download_canonicals else config.FASTA_DIR
        run_fasta_download(enforce_length_filter=enforce, output_dir=out_dir)
        print("\n")
        
    if args.all or args.align or args.align_accurate:
        in_dir = config.FASTA_CANONICALS_DIR if args.download_canonicals else config.FASTA_DIR
        run_alignment(accurate_mode=args.align_accurate, input_dir=in_dir)
        print("\n")

if __name__ == "__main__":
    main()
