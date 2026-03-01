# miRNA-Analysis: Architettura del Progetto

Il progetto "miRNA-Analysis" è stato recentemente rifattorizzato seguendo il paradigma della programmazione orientata agli oggetti (Object-Oriented Programming - OOP). Questa scelta architetturale migliora la manutenibilità, la riusabilità del codice e la separazione delle responsabilità (Separation of Concerns).

L'intero flusso della pipeline di analisi (dal reperimento dei dati su Ensembl all'allineamento delle sequenze) è ora orchestrato da una serie di moduli indipendenti ma cooperanti, centralizzati nel modulo `config.py` e nella directory `core/`.

---

## Schema Architetturale

La pipeline è composta dai seguenti componenti principali:

1.  **Configurazione Globale (`config.py`)**
2.  **Core Modules (`core/`)**
    *   `EnsemblClient` (Gestione API)
    *   `TranscriptAnalyzer` (Analisi Dati)
    *   `FastaDownloader` (Download Sequenze)
    *   `MafftAligner` (Allineamento Multiplo)
3.  **Orchestratore (`main.py`)**

---

## Moduli e Responsabilità delle Classi

Di seguito viene descritta nel dettaglio la responsabilità di ciascuna classe e modulo all'interno del progetto.

### 1. Modulo di Configurazione (`config.py`)

**Responsabilità:** Centralizzare tutte le costanti "hard-coded", i parametri operativi e i percorsi di output.
*   **Contenuto:**
    *   **Input Target:** `DEFAULT_GENE_LIST` e `DEFAULT_SPECIES_LIST` (definiscono quali geni e specie processare di default).
    *   **Regole di Business (Filtri FASTA):** `CANONICAL_TOLERANCE_BP` (es. 550) e `MAX_LENGTH_DIFF_BP` (es. 1000). Queste costanti determinano le soglie stringenti per cui un trascritto viene scaricato, scelto come alternativa o scartato definitivamente se differisce troppo dal canonico umano.
    *   **Rete/I/O:** Percorsi per le cartelle di output (`FASTA_DIR`), nome del JSON in uscita (`OUTPUT_JSON`) e i parametri di rate limiting per le chiamate web (`API_PAUSE_SECONDS`).

Avere queste variabili raggruppate permette di modificare il comportamento dell'intera pipeline senza dover mai toccare la logica interna delle classi sottostanti.

### 2. Il core logic (`core/`)

#### 2.1 `EnsemblClient` (`core/api.py`)
**Responsabilità:** Gestire tutte le comunicazioni di rete con la Ensembl REST API.
*   **Caratteristiche OOP:** Incapsula l'URL di base, gli headers HTTP (es. scambiandoli tra `application/json` e `text/x-fasta`), e la logica di retry/rate-limiting.
*   **Vantaggio:** Il resto dell'applicazione non deve mai importare librerie come `requests` o conoscere formati URL. Chiama semplicemente metodi astratti come `get_gene_lookup(species, gene)` o `get_cdna_sequence_fasta(id)`, ricevendo oggetti Python puliti.

#### 2.2 `TranscriptAnalyzer` (`core/analyzer.py`)
**Responsabilità:** Analizzare e normalizzare le complesse risposte JSON restituite dall'API in metriche e strutture dati utili alla nostra pipeline.
*   **Caratteristiche OOP:** Contiene metodi statici e di istanza per il parsing puro. Si occupa in esclusiva di scartare trascritti non interessanti (es. non `protein_coding`), calcolare la lunghezza del cDNA verificando gli esoni, e consolidare il JSON ad albero finale.
*   **Vantaggio:** Separa la fase diagnostica ed estreattiva dei dati dalla logica di scaricamento (Download) o di trasmissione (API). 

#### 2.3 `FastaDownloader` (`core/downloader.py`)
**Responsabilità:** Implementare la "logica di business" vera e propria legata al salvataggio fisico delle sequenze nucleotidiche ottimali.
*   **Caratteristiche OOP:** Questa classe fa da "ponte" tra `EnsemblClient` (da cui trae i dati e il testo file) e `TranscriptAnalyzer` (che usa per giudicare le lunghezze). Applicazione logica decisionale con due modalità distinte:
    1.  **Filtro rigoroso sulle lunghezze:** Estrae il canonico umano come *baseline* (Lunghezza L). Nelle altre specie, prende il canonico se si trova entro un delta di tolleranza ($\pm$ 550 bp rispetto a L). Altrimenti, attua il fallback con il trascritto di lunghezza più affine. Scarta ogni trascritto discorde per natura molecolare (> 1000 bp rispetto a L).
    2.  **Modalità Canonica (Opzionale):** Ignora completamente calcoli e penalità di scarto, costringendo lo script a recuperare solamente i filamenti marcati con l'omonimo attributo "canonica" e depositandoli indenni nella cartella `fasta_canonicals_output`.
*   **Vantaggio:** Toda l'intelligenza di "cosa" scaricare è isolata qui. Se in futuro i parametri di download cambiano, occorrerà modificare solo i filtri di questa classe senza intaccare l'API reader o la funzione di log.

#### 2.4 `MafftAligner` (`core/aligner.py`)
**Responsabilità:** Agire come orchestratore e wrapper per la Command Line di sistema del tool `mafft`.
*   **Caratteristiche OOP:** Incapsula le funzionalità I/O su filesystem. Entra autonomamente nelle cartelle generate (`fasta_output/GeneX` o `fasta_canonicals_output/GeneX`), concatena i file indipendenti convertendone il case string (`.upper()`) e ripulendone gli header aggiungendo i tag di specie. 
    A questo punto apre un processo standard (subprocess) demandando l'elaborazione algoritmica a MAFFT.
    *   Fornisce **due layer di precisione del calcolatore**:
        - L'engine euristico standard (bandiera `--auto`).
        - Lo stremo motore iterativo matematico di precisione `L-INS-i` (bandiera `--localpair --maxiterate 1000`) utile per dataset circoscritti e lunghe coppie di base.
*   **Vantaggio:** Rende il programma indipendente dal modulo che produce i FASTA. Può agire su cartelle pre-esistenti e gestisce silenziosamente gli errori di sistema legati all'eseguibile binario. Garantisce uscite in nomenclatura separata evitando fastidiose ostruzioni di file.

---

### 3. Orchestratore CLI (`main.py`)
**Responsabilità:** Essere l'unico vero "Punto d'Ingresso" (Entrypoint) del programma per l'utente finale.
*   **Caratteristiche:** Non contiene logica di business o calcoli genetici, ma si avvale del modulo nativo `argparse` per esporre una Command Line Interface.
*   Istanzia i vari componenti lato `core/` in base alle precise richieste dell'utente lette da terminale (es. comando parziale `--download` piuttosto che intero start-to-finish `--all`). 
*   **Vantaggio:** Mantiene l'applicativo estremamente elegante, permettendo in futuro l'inserimento indolore di nuove funzionalità, senza alterare la struttura del software profonda.
