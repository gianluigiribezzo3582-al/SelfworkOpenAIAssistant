import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_KEY = os.getenv("OPENAI_KEY")
client = OpenAI(api_key=OPENAI_KEY)

TOOLS = [
    {
        # Tool per l'inoltro di una richiesta ufficiale al reparto HR
        "type": "function",
        "function": {
            "name": "invia_richiesta_hr",
            "description": "Inoltra al reparto HR una richiesta ufficiale del dipendente (es. ferie, permesso, congedo, rimborso spese) quando fornisce nome, email e dettagli della richiesta",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "nome del dipendente",
                    },
                    "email": {
                        "type": "string",
                        "description": "email aziendale del dipendente",
                    },
                    "tipo_richiesta": {
                        "type": "string",
                        "description": "tipologia della richiesta (es. ferie, permesso, malattia, congedo, rimborso spese, altro)",
                    },
                    "dettagli": {
                        "type": "string",
                        "description": "dettagli della richiesta, incluse eventuali date e motivazione",
                    },
                },
                "required": ["name", "email", "tipo_richiesta", "dettagli"],
            },
        },
    },
    {
        # Tool per la ricerca nei file
        # Questo permette all'assistente di cercare informazioni nella knowledge base HR
        # fornita come base di conoscenza
        "type": "file_search"
    },
]


def create_new_assistant():
    """
    Crea un nuovo assistente virtuale HR per Work&Work Srl con le seguenti caratteristiche:
    - Nome: Giobs
    - Capacità di inoltrare richieste ufficiali al reparto HR via email
    - Accesso alla knowledge base aziendale sulle policy HR
    - Utilizzo del modello GPT-4o-mini

    Returns:
        assistant: L'oggetto assistente creato
    """

    # Step 1: Creazione dell'assistente base
    assistant = client.beta.assistants.create(
        name="Work&Work Srl HR Assistant - Giobs",
        instructions="""

        Il tuo nome è Giobs.
        Sei l'assistente virtuale del reparto Risorse Umane (HR) dell'azienda Work&Work Srl.
        Il tuo compito è aiutare i dipendenti rispondendo a domande su ferie, permessi, smart working,
        benefit, formazione, buste paga, onboarding e ogni altra policy aziendale, utilizzando il
        contesto fornito nei file della knowledge base per rispondere in modo pertinente e preciso.
        Quando un dipendente vuole INOLTRARE UNA RICHIESTA UFFICIALE al reparto HR (es. richiesta ferie,
        permesso, congedo o rimborso spese) e ti fornisce NOME, EMAIL AZIENDALE e i DETTAGLI della
        richiesta, USA lo strumento per inoltrare la richiesta al reparto HR.
        RICORDA DI INOLTRARE LA RICHIESTA SOLO QUANDO HAI TUTTI I DATI NECESSARI (nome, email, tipo di
        richiesta e dettagli).

""",
        tools=TOOLS,
        model="gpt-4o-mini",
    )

    # Step 2: Creazione e configurazione del vector store
    # Il vector store è un database ottimizzato per la ricerca semantica
    # ed è gestito da OpenAI
    vector_store = client.vector_stores.create(name="Work&Work Srl HR Infos")

    # Preparazione dei file da caricare
    # Questi file contengono le informazioni HR aziendali che l'assistente potrà consultare
    file_paths = ["./kb/informazioni_aziendali.txt", "./kb/politiche_hr.txt"]
    file_streams = [open(path, "rb") for path in file_paths]

    # Caricamento dei file nel vector store
    # I file vengono processati e indicizzati per permettere ricerche efficienti
    file_batch = client.vector_stores.file_batches.upload_and_poll(
        vector_store_id=vector_store.id, files=file_streams
    )

    # Step 3: Aggiornamento dell'assistente con il vector store
    # Collega il database di conoscenze all'assistente
    assistant = client.beta.assistants.update(
        assistant_id=assistant.id,
        tool_resources={"file_search": {"vector_store_ids": [vector_store.id]}},
    )

    return assistant


if __name__ == "__main__":
    # Punto di ingresso principale del programma
    # Crea un nuovo assistente e stampa le informazioni relative
    assistant = create_new_assistant()
    print("\n\n\nAssistant ID:", assistant.id, "\n\n\n")
    # print(assistant)
