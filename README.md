# RAT — Remote Administration Tool

Projet de Remote Administration Tool (RAT) en Python, composé d'un serveur de commande et d'un agent client communiquant via TCP chiffré (TLS).

## Prérequis

- Python 3.11+
- Poetry

## Installation

```bash
git clone <url-du-repo>
cd rat_project
poetry install
```

Les certificats TLS sont générés automatiquement au premier lancement du serveur. Pour les générer manuellement :

```bash
poetry run python -m rat.common.tls
```

## Utilisation

### Lancer le serveur

```bash
poetry run rat-server
```

Options :
- `--host` : adresse d'écoute (défaut : `0.0.0.0`)
- `--port` : port d'écoute (défaut : `4444`)
- `--cert` / `--key` / `--ca` : chemins vers les certificats
- `-v` : mode verbeux

### Lancer le client (agent)

```bash
poetry run rat-client --host <ip_serveur>
```

Options :
- `--host` : adresse du serveur (défaut : `127.0.0.1`)
- `--port` : port du serveur (défaut : `4444`)
- `--ca` : chemin vers le certificat CA (défaut : `certs/ca.pem`)
- `-v` : mode verbeux

## Commandes du serveur

| Commande | Description |
|---|---|
| `sessions` | Lister les agents connectés |
| `interact <id>` | Interagir avec un agent |
| `help` | Afficher l'aide |
| `exit` | Quitter le serveur |

## Commandes agent

| Commande | Description |
|---|---|
| `help` | Lister les commandes disponibles |
| `download <path>` | Télécharger un fichier depuis l'agent |
| `upload <local> <remote>` | Envoyer un fichier vers l'agent |
| `shell <cmd>` | Exécuter une commande shell |
| `ipconfig` | Configuration réseau de l'agent |
| `screenshot` | Capture d'écran |
| `search <pattern> [dir]` | Rechercher un fichier |
| `hashdump` | Extraire les hashs (SAM/shadow) |
| `keylogger <start\|stop\|dump>` | Enregistreur de frappe |
| `webcam_snapshot` | Photo webcam |
| `webcam_stream [durée]` | Flux vidéo webcam |
| `record_audio [durée]` | Enregistrement audio |
| `back` | Retour au menu principal |

## Architecture

```
rat/
  common/
    protocol.py    # protocole de communication (JSON length-prefixed)
    tls.py         # génération de certificats et contextes TLS
  client/
    agent.py       # agent principal (connexion, boucle de commandes)
    handlers.py    # implémentation des 12 commandes
  server/
    sessions.py    # gestion des sessions agents
    listener.py    # acceptation des connexions TLS
    console.py     # interface interactive du serveur
tests/
  conftest.py      # fixtures partagées (certificats, paire TLS)
  test_*.py        # tests unitaires
```

## Protocole

La communication utilise un protocole JSON length-prefixed sur TLS :

1. En-tête de 4 octets (big-endian uint32) indiquant la taille du message
2. Corps JSON encodé en UTF-8
3. Les données binaires (fichiers, captures) sont encodées en base64 dans le JSON

Le flux webcam utilise un sous-protocole multi-messages :
- `{"streaming": true}` pour signaler le début
- `{"frame": "<base64>"}` pour chaque image
- `{"stream_end": true}` pour signaler la fin

## Tests

```bash
poetry run pytest -v
```

## Docker

### Construire l'image

```bash
docker build -t rat-server .
```

### Lancer avec docker-compose

```bash
docker-compose up
```

Le serveur écoute sur le port 4444. Les certificats et les fichiers récupérés sont persistés via des volumes.

## Développement

Le projet utilise :
- **Poetry** pour la gestion des dépendances
- **ruff** via pre-commit pour le formatage et le linting
- **pytest** pour les tests unitaires
- **logging** pour les logs (pas de `print`)

Installer les hooks pre-commit :

```bash
poetry run pre-commit install
```
