# Assistant IA dans projet Agile

Application web complète qui assiste les équipes Agile grâce à l'IA :
génération de user stories, cas de test, scripts Robot Framework et rapports de test.

## Fonctionnalités

| Feature | Description |
|---------|-------------|
| User Stories | Génération avec priorisation MoSCoW |
| Cas de test | Génération structurée (max 15 par user story) |
| Scripts Robot | Génération de fichiers `.robot` automatisés |
| Rapport de test | PV de test complet avec analyse et recommandations |
| Exports | JSON, CSV, Markdown, Texte, Jira, Xray, PDF |
| Providers IA | OpenAI, Anthropic, Azure OpenAI, Ollama (local) |

## Installation

```bash
# 1. Cloner / copier le projet
cd agile-ai-assistant

# 2. Créer un environnement virtuel (recommandé)
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
python app.py
```

L'interface est disponible sur **http://localhost:8000**

## Configuration des providers

### OpenAI
1. Allez dans **Configuration IA** → sélectionnez **OpenAI**
2. Entrez votre clé API (`sk-...`)
3. Choisissez le modèle (GPT-4o recommandé)
4. Cliquez **Sauvegarder**, puis **Tester la connexion**

### Anthropic
1. Sélectionnez **Anthropic**
2. Entrez votre clé API Anthropic
3. Choisissez le modèle (Claude Sonnet 4.6 recommandé)

### Azure OpenAI
1. Sélectionnez **Azure OpenAI**
2. Renseignez : Clé API, Endpoint, Nom du déploiement, Version API

### Ollama (local, gratuit)
1. Installez Ollama : https://ollama.com
2. Téléchargez un modèle : `ollama pull llama3`
3. Sélectionnez **Ollama (Local)** dans l'app
4. Cliquez **Récupérer les modèles** pour lister les modèles disponibles

## Structure du projet

```
.
├── app.py                  # Point d'entrée
├── requirements.txt
├── config.json             # Config générée automatiquement
├── backend/
│   ├── llm/                # Couche d'abstraction LLM
│   │   ├── base.py
│   │   ├── factory.py
│   │   ├── openai_provider.py
│   │   ├── anthropic_provider.py
│   │   ├── azure_provider.py
│   │   └── ollama_provider.py
│   ├── routes/             # Endpoints FastAPI
│   └── exporters/          # Formatters et générateur PDF
└── frontend/
    ├── index.html
    ├── css/style.css
    └── js/                 # Logique frontend par page
```

## Exemple d'utilisation

1. **Configurer** : Renseignez votre clé OpenAI ou lancez Ollama
2. **User Stories** : Décrivez votre besoin → obtenez des user stories MoSCoW
3. **Cas de test** : Collez une user story → obtenez jusqu'à 15 cas de test
4. **Robot Framework** : Importez les cas de test → obtenez un script `.robot`
5. **Rapport** : Collez vos résultats → obtenez un PV de test complet
