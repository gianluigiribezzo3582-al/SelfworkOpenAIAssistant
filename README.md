# Giobs - Assistente HR per Work&Work Srl

Assistente virtuale basato su OpenAI Assistants API e [Chainlit](https://docs.chainlit.io/), sviluppato per il reparto HR dell'azienda fittizia Work&Work Srl. Risponde a domande sulle policy aziendali (ferie, permessi, smart working, benefit, onboarding, ecc.) attingendo da una knowledge base interna e può inoltrare via email le richieste ufficiali dei dipendenti al reparto HR. (Tramite chiave resend delle API di OpenAI)

## Prerequisiti

- Python `>=3.10, <3.14`
- [Poetry](https://python-poetry.org/docs/#installation) per la gestione delle dipendenze
- Una API key OpenAI con accesso alle Assistants API ([platform.openai.com](https://platform.openai.com))
- Una API key [Resend](https://resend.com/emails) per l'invio delle email (opzionale, necessaria solo per l'inoltro delle richieste HR)

## 1. Clonare la repository

```bash
git clone https://github.com/gianluigiribezzo3582-al/SelfworkOpenAIAssistant
cd <NOME_CARTELLA_REPOSITORY>
```

## 2. Configurare le variabili d'ambiente

Copia il file di esempio e compilalo con le tue chiavi:

```bash
cp .env.example .env
```

Apri `.env` e valorizza le seguenti variabili:

```
OPENAI_KEY=      # la tua API key OpenAI
RESEND_KEY=      # la tua API key Resend (per l'invio email delle richieste HR)
ASSISTANT_ID=    # verrà generato al punto 4, lascialo vuoto per ora
```

## 3. Installare le dipendenze

```bash
poetry install
eval $(poetry env activate)
```

## 4. Creare l'assistente OpenAI

Questo comando va eseguito **una sola volta** (o ogni volta che si vuole ricreare l'assistente da zero): crea l'assistente "Giobs" su OpenAI, carica i file della knowledge base (`kb/`) in un vector store e collega tutto insieme.

Va lanciato dalla root del progetto, in modo che i percorsi relativi ai file della knowledge base (`./kb/...`) vengano risolti correttamente:

```bash
python giobs/create_assistant.py
```

Il comando stampa in output un `Assistant ID` (es. `asst_xxxxxxxxxxxx`). Copialo e incollalo nel file `.env` come valore di `ASSISTANT_ID`:

```
ASSISTANT_ID=asst_xxxxxxxxxxxx
```

## 5. Avviare l'applicazione

```bash
chainlit run giobs/__init__.py -w
```

Il flag `-w` (`--watch`) ricarica automaticamente l'app ad ogni modifica del codice durante lo sviluppo.

L'app sarà raggiungibile su [http://localhost:8000](http://localhost:8000).

## 6. Testare l'assistente

Nella chat che si apre nel browser puoi provare, ad esempio:

- `Quanti giorni di ferie ho a disposizione ogni anno?`
- `Come funziona lo smart working in Work&Work Srl?`
- `"Vorrei richiedere due giorni di ferie dal 20 al 21 agosto. Manda una mail all'indirizzo [indirizzo@email.it]*`
N.B. Questo invierà una mail alla mail collegata alla chiave resend del proprio account OpenAI

Le prime due domande vengono risposte tramite ricerca semantica (`file_search`) sui file in `kb/`. La terza attiva il tool `invia_richiesta_hr`, che inoltra la richiesta via email tramite Resend.

## Struttura del progetto

```
.
├── .chainlit/
│   └── config.toml          # configurazione dell'interfaccia Chainlit
├── giobs/
│   ├── __init__.py          # entry point Chainlit (on_chat_start, on_message)
│   ├── chat_logic.py        # logica di gestione dei thread e delle tool call
│   └── create_assistant.py  # script per creare/configurare l'assistente OpenAI
├── kb/
│   ├── informazioni_aziendali.txt  # knowledge base: informazioni generali su Work&Work Srl
│   └── politiche_hr.txt            # knowledge base: policy HR dettagliate
├── public/                  # asset statici e stile dell'interfaccia (loghi, CSS, tema)
├── .env.example              # template delle variabili d'ambiente
├── chainlit.md               # messaggio di benvenuto mostrato nella UI
└── pyproject.toml            # dipendenze del progetto (Poetry)
```

## Note

- Per aggiornare la knowledge base è sufficiente modificare i file in `kb/` e rilanciare `python giobs/create_assistant.py` per rigenerare l'assistente con i contenuti aggiornati (aggiornando poi `ASSISTANT_ID` nel `.env` se viene creato un nuovo assistente).
- La cartella `public/` contiene lo stile grafico dell'interfaccia (CSS, loghi, tema) ed è indipendente dalla logica applicativa descritta sopra.
