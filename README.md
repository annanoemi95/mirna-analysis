# miRNA-Analysis: Ensembl cDNA Extractor & Alignment Pipeline

Questa pipeline è composta da una serie di script Python sviluppati per interagire con l'**Ensembl REST API**, estrarre informazioni sui trascritti (geni *protein_coding*), scaricarne le sequenze cDNA in formato FASTA (con logiche specifiche di filtraggio basate sulla lunghezza) ed infine effettuare un allineamento multiplo usando **MAFFT**.

---

## 🛠 Requisiti di Sistema
Per eseguire l'interezza della pipeline, è necessario avere installato:

1. **Python 3.x**
2. La libreria Python **`requests`** (per le chiamate API)
   ```bash
   pip install requests
   ```
3. La libreria Python **`biopython`** (utilizzata per parserizzare l'output dell'allineamento)
   ```bash
   sudo apt-get install python3-biopython
   # (Alternativa: pip install biopython)
   ```
4. L'eseguibile di sistema **`mafft`** (necessario per generare i file `.clustal`)
   ```bash
   sudo apt-get install mafft
   ```

---

## 📂 Struttura del Progetto (Nuova Architettura OOP)

Il codice è stato refattorizzato per garantire riutilizzabilità e pulizia, usando il paradigma Object-Oriented.

### `config.py`
Gestisce la configurazione globale. Qui si definiscono:
- `DEFAULT_GENE_LIST` e `DEFAULT_SPECIES_LIST` (Le liste target)
- Le costanti di filtro e fallback (es. `MAX_LENGTH_DIFF_BP = 1000`, `CANONICAL_TOLERANCE_BP = 550`)
- Le path di output (es. directory `FASTA_DIR`)

### Directory `core/`

Questa directory centralizza tutti i moduli funzionali sotto forma di Classi Python:

1. **`api.py`** (`EnsemblClient`): 
   Client specializzato per le richieste alla Ensembl REST API. Gestisce gli endpoint per ottenere dettagli del gene e file cDNA/FASTA implementando i protocolli di rate-limiting e retry ottimali.
2. **`analyzer.py`** (`TranscriptAnalyzer`):
   Analizza il JSON restituito da Ensembl estrapolandone le variazioni trascrizionali, identificando i file `protein_coding`, e calcolando esattamente le loro lunghezze nucleotidiche partendo dagli esoni scaricati.
3. **`downloader.py`** (`FastaDownloader`):
   Logica di business di download dei file. Si interfaccia con `EnsemblClient` e `TranscriptAnalyzer` per selezionare e salvare *esclusivamente* i trascritti migliori.
   **Logica di filtraggio FASTA:**
   - Cerca il canonico umano come *baseline* (Lunghezza L).
   - Nelle altre specie, prende il canonico se entro *$\pm$550* nucleotidi da L. In caso contrario prende il trascritto la cui lunghezza si avvicina di più.
   - **Scarto**: Se il miglior trascritto locale eccede in lunghezza per oltre *1000* basi rispetto a L, viene ignorato.
4. **`aligner.py`** (`MafftAligner`):
   Converte, fonde e concatena i FASTA all'interno di ciascuna sottocartella gene, applicando header puliti, iniettando la label con la Specie e normalizzando l'intero nucleotidico in `UPPERCASE`. Successivamente invoca `mafft` tramite subprocess system-call ed outputta il `.clustal` finale.

### `main.py` (L'orchestratore CLI)
Il file di entrata principale, ora trasformato in uno strumento a riga di comando che importa uniformemente i moduli sopracitati. Consente l'esecuzione granulare modulare.

---

## 🚀 Flusso di Esecuzione Standard (Come usare)

Essendo passato a uno schema CLI (*Command Line Interface*), `main.py` accetta argomenti per determinare la fase della pipeline da lanciare.

Se lanciato vuoto:
```bash
python main.py --help
```

Puoi scegliere di lanciare spezzoni del programma selettivamente:
1. **Per generare solo il JSON aggregato dei log dei trascritti:**
   ```bash
   python main.py --json
   ```
2. **Per avviare il download FASTA**:
   ```bash
   python main.py --download               # 2.A: Download standard (con filtri di tolleranza su fasta_output/)
   python main.py --download-canonicals    # 2.B: Esclude iterazioni, scarica SOLO trascritti canonici validi in una nuova cartella ("fasta_canonicals_output")
   ```
3. **Per forzare l'allineamento MAFFT nelle cartelle attuali:**
   ```bash
   python main.py --align                  # 3.A: Usa mafft in --auto mode (Veloce/Standard)
   python main.py --align-accurate         # 3.B: Forza mafft ad usare L-INS-i mode (Estremamente accurato ma lento. Ideale per canonici)
   ```

**Esecutive rapide (Shortcuts):**
- **Esecuzione Vecchia/Standard Completa:**
  ```bash
  python main.py --all
  ```
- **Esecuzione Canonica Accurata (La combinazione per L-INS-i perfetto):**
  ```bash
  python main.py --download-canonicals --align-accurate
  ```

