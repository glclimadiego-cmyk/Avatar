# Montaggio su un'altra macchina

Il montaggio dei video usa solo i processori. Si può fare qui o, se è accesa, su una macchina Linux con più processori.

1. Chiedere a chi gestisce la macchina se è accesa e libera. Se non risponde o è spenta: si monta qui come sempre.
2. Qui: `voce`, `prepara`, `schemi_a_pezzi.js`, `timeline`; poi
   `CORSO=<corso> python3 pipeline/pacchetto_montaggio.py <cartella>` (tar, pezzi da 4,9 MB, SHA256SUMS.txt).
3. I pezzi vanno in una cartella Drive privata: contengono la voce di Diego e schermate interne.
4. Là: `cat montaggio-<corso>.tar.0* | tar x`, `cd montaggio-<corso>`, `./monta.sh [processi]`.
   Servono `ffmpeg`, `python3`, `python3-venv`. In `risultati/`: capitoli mp4 e srt, tempi, impronte.
5. I capitoli tornano in `output/<corso>/capitoli/`; `consegna_corso.py` e il deposito si fanno sempre da qui.
6. A fine lavoro sull'altra macchina si cancella tutta la cartella.

`LAVORI` è il numero di processi: ogni capitolo è diviso in pezzi da 10 secondi montati in parallelo,
quindi anche un breve (un capitolo solo) usa tutti i processori. Se la macchina esterna non va, lo stesso corso si monta qui.
