# Richiesta per lo sviluppo del gestionale — «🎬 Video Corsi»: pubblicare e togliere episodi in blocco

Da Diego, 4/12/2026. Da incollare nella sessione che sviluppa il gestionale. Riguarda la sezione **«🎬 Video Corsi»**, la parte «Da revisionare» e l'elenco degli episodi di un corso.

## Perché

Quando un corso viene rifatto (per esempio Fatturazione, Commesse e Preventivi sulla v333, Analisi progetto sulla v334), arrivano «Da revisionare» 12–15 episodi alla volta, più il video di aggiornamento. Oggi vanno pubblicati uno per uno. Gli episodi vecchi, con nomi che non esistono più, vanno tolti anche loro uno per uno. Con quattro corsi sono più di 50 episodi da pubblicare e circa 30 da togliere.

## 1. «Pubblica tutto il corso» in «Da revisionare»

- In «Da revisionare», raggruppare gli episodi per corso, con il titolo del corso e il numero di episodi in attesa.
- Su ogni gruppo un pulsante **«Pubblica tutti (N)»**, con le caselle per escludere singoli episodi prima di confermare (per esempio il video di aggiornamento, che si vuole rivedere).
- Una finestra di conferma che elenca gli episodi che verranno pubblicati.
- Chi può farlo: le stesse persone che oggi possono pubblicare un episodio. Nessun permesso nuovo, nessun ruolo in più.

## 2. «Togli gli episodi superati»

- Quando un corso riceve episodi nuovi, gli episodi già pubblicati il cui nome non c'è più nell'elenco attuale del corso vanno segnalati come **«superati»**. Esempio: Fatturazione aveva `09-incasso-e-nota-di-credito`, oggi ha `09-al-commercialista`.
- L'elenco atteso degli episodi arriva con il deposito: ogni manifesto ha il corso e l'episodio. Se serve, il deposito può mandare anche l'elenco completo degli episodi del corso.
- Un pulsante **«Archivia i superati (N)»**, con l'elenco e le caselle, e una conferma.
- Archiviare, non cancellare: si devono poter recuperare.
- I video di aggiornamento (episodi numerati da 90 in su) non vanno mai segnalati come superati: restano finché Diego non li toglie lui.

## 3. Cosa NON cambia

- Il token del deposito resta com'è: deposita soltanto. Non pubblica, non archivia, non cancella. Pubblicare e togliere resta una decisione di una persona nell'app.
- Chi vede i corsi e gli episodi resta legato al ruolo come oggi: questa modifica non deve far vedere a nessuno un corso che oggi non vede.

## Come verificare

- Depositare due o tre episodi di prova di un corso: in «Da revisionare» compaiono raggruppati sotto il corso.
- «Pubblica tutti» con un episodio escluso: si pubblicano tutti gli altri, quello escluso resta «Da revisionare».
- Depositare un corso con un episodio rinominato: quello vecchio compare tra i «superati». «Archivia i superati» lo toglie dalla vista ma si può recuperare. Gli episodi 90+ non compaiono mai tra i superati.
- Con un utente senza il permesso di pubblicare, i pulsanti non compaiono.
- Aggiornare il capitolo «🎬 Video Corsi» del Manuale.
