# Installation

## Prérequis

- Linux avec systemd utilisateur (testé sur Ubuntu 26.04).
- Codex Desktop (paquet `chatgpt`), connecté à un compte ChatGPT.
- Python 3.14 (le module `compression.zstd` sert à lire les historiques compressés), avec `aiohttp`, `cryptography` et `Pillow`. Versions vérifiées : aiohttp 3.13.3, cryptography 46.0.5, Pillow 12.1.1.
- Claude Code installé dans `~/.local/bin/claude` et connecté (`claude` puis `/login`). Version vérifiée : 2.1.318.
- Facultatif : Antigravity (`~/.local/bin/agy`) pour Gemini ; pour GLM et DeepSeek, une passerelle GPU compatible OpenAI, sa clé dans `~/.codex/gateway.key` et son adresse dans `~/.codex/gpu-gateway.url` (exemple : [config/gpu-gateway.url.example](../config/gpu-gateway.url.example)).

## Installation automatique

```bash
./scripts/install.sh
```

Le script :

1. copie `relay/` vers `~/.codex/gateway-compat/`, `claude-code-bridge/` vers `~/.local/share/codex-claude-bridge/`, `gpu-agents/` vers `~/.local/share/codex-gpu-agents/`, les commandes `codex-relays-check`, `codex-relay-sync` et `gpu-agents` vers `~/.local/bin/`, et la compétence vers `~/.codex/skills/model-routing/` ;
2. sauvegarde chaque dossier existant sous `<dossier>.backup-<date>` avant de l’écraser ;
3. installe les services de `systemd/` et les active ;
4. écrit `~/.codex/relay-guard/config-required.toml` puis lance `codex-relays-check`, qui ajoute à `config.toml` les réglages manquants (sauvegarde dans `~/.codex/relay-guard/`) ;
5. lance la suite de tests.

Redémarrez ensuite Codex Desktop : « Claude Opus », « Claude Fable » et « Claude Sonnet » apparaissent dans le sélecteur de modèles.

Options : `--no-tests`, `--no-services`, `--sync` (le dépôt suit ensuite le relais actif, voir [Synchronisation automatique](../README.md#synchronisation-automatique)).

## Installation manuelle

1. Copier les dossiers comme ci-dessus.
2. Ajouter à `~/.codex/config.toml` le contenu de [config/config.toml.snippet](../config/config.toml.snippet).
3. Ajouter à `~/.codex/AGENTS.md` le passage de [config/AGENTS.snippet.md](../config/AGENTS.snippet.md) pour que les modèles connaissent la délégation à Claude Code.
4. Copier les fichiers de `systemd/` dans `~/.config/systemd/user/`, puis :

```bash
systemctl --user daemon-reload
systemctl --user enable --now codex-model-router codex-relays-check.path codex-relays-check.timer
```

## Adapter à une autre machine

- **Passerelle GPU :** écrivez son adresse dans `~/.codex/gpu-gateway.url` (mode 0600), ou passez-la à l’installation : `CODEX_GPU_GATEWAY_URL=http://ma-passerelle:4000 ./scripts/install.sh`. Sans adresse, le routeur fonctionne pour OpenAI, Claude et Gemini et n’affiche pas les modèles GPU ; le connecteur `gpu_agents` reste installé mais n’a alors aucun modèle à lancer.
- **Connecteur gpu_agents :** ses réglages (nombre d’agents, concurrence, modèles autorisés) se changent avec `gpu-agents config` et restent dans `~/.local/share/codex-gpu-agents/config.json`, non versionné.
- **Machine sans Codex Desktop (CI, serveur, tests) :** quand une requête n’indique pas la version de Codex (Codex Desktop l’envoie dans son en-tête `User-Agent`), le routeur la lit avec `/usr/lib/chatgpt/resources/codex --version`, puis avec la commande `codex` du `PATH`. Si aucune des deux n’existe, le catalogue répond `503 Unable to determine the installed Codex version`. Indiquez alors la version avec la variable `CODEX_CLIENT_VERSION` :

  ```bash
  CODEX_CLIENT_VERSION=0.167.0 ./scripts/run-tests.sh
  ```

  Pour le service du routeur, ajoutez-la avec `systemctl --user edit codex-model-router` :

  ```ini
  [Service]
  Environment=CODEX_CLIENT_VERSION=0.167.0
  ```

  La valeur doit avoir la forme `x.y.z`, avec un suffixe facultatif comme `-alpha.3` ; une valeur mal formée est ignorée. Ne la définissez pas sur une machine où Codex Desktop est installé : elle remplacerait la version détectée et ne suivrait plus ses mises à jour. La [GitHub Action](../.github/workflows/ci.yml) l’utilise parce que son serveur n’a pas Codex Desktop.

- **Requêtes Claude simultanées :** le routeur traite au plus 3 requêtes Claude à la fois, sous-agents compris (voir [Sous-agents](fonctionnement-claude.md#sous-agents)). Pour changer cette valeur, de 1 à 8, ajoutez la variable `CODEX_CLAUDE_CONCURRENCY` avec `systemctl --user edit codex-model-router` :

  ```ini
  [Service]
  Environment=CODEX_CLAUDE_CONCURRENCY=4
  ```

  puis redémarrez le routeur avec `systemctl --user restart codex-model-router`. Une valeur plus haute lance plus de sous-agents Claude en parallèle, mais consomme plus vite la limite de votre abonnement Claude.

- **Arrêt des commandes après `interrupt_agent` :** activé par défaut pour les sous-agents Claude et Gemini (voir [Sous-agents](fonctionnement-claude.md#commandes-arrêtées-après-interrupt_agent)). Pour le désactiver, ajoutez `Environment=CODEX_INTERRUPT_STOPS_COMMANDS=0` avec `systemctl --user edit codex-model-router`, puis redémarrez le routeur.

- **Taille maximale des requêtes :** Codex renvoie tout l’historique du chat à chaque requête, captures d’écran comprises. Le routeur accepte jusqu’à 256 Mo par requête. Pour changer cette valeur, de 1 à 1024 Mo, ajoutez la variable `CODEX_RELAY_MAX_BODY_MB` avec `systemctl --user edit codex-model-router` :

  ```ini
  [Service]
  Environment=CODEX_RELAY_MAX_BODY_MB=512
  ```

  Redémarrez ensuite le routeur avec `systemctl --user restart codex-model-router`.

## Mettre à jour

```bash
git pull && ./scripts/install.sh
```

