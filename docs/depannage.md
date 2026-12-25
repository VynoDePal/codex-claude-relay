# Dépannage

| Symptôme | Cause probable | Que faire |
|---|---|---|
| « Claude Opus », « Claude Fable » ou « Claude Sonnet » absent du sélecteur | routeur arrêté, routeur pas redémarré depuis la mise à jour, ou `openai_base_url` perdu après une mise à jour de Codex | `codex-relays-check`, `systemctl --user restart codex-model-router`, puis redémarrer Codex Desktop |
| Le sélecteur affiche encore « Claude » | catalogue en cache dans Codex Desktop, ou routeur pas redémarré | `systemctl --user restart codex-model-router`, puis redémarrer Codex Desktop |
| `Unsupported image-conversation item: …` | nouveau type d’élément Codex | le relais le transmet désormais en texte ; signalez le type à corriger |
| Compaction toutes les quelques minutes | ancien comptage cumulé des tokens | vérifier que le relais est à jour |
| `history exceeds the recovery size limit` | historique local de plus de 4 Go | augmenter `MAX_READ_BYTES` dans `claude_history.py` ou repartir d’un résumé |
| `invalid_encrypted_content` en repassant à OpenAI | résumé chiffré par le relais envoyé à OpenAI | corrigé dans `combined_proxy.py` |
| Claude dit ne plus avoir d’outils | tentative d’outil interne de Claude Code | `journalctl --user -u codex-model-router | grep codex-relay` |
| Clics décalés dans Chrome | capture réduite | le relais indique le facteur à côté de chaque capture |
| Aucun modèle GPU dans le sélecteur | `~/.codex/gpu-gateway.url` ou `~/.codex/gateway.key` absent, ou passerelle injoignable | écrire l’adresse et la clé, puis `systemctl --user restart codex-model-router` |
| `503 Unable to determine the installed Codex version`, ou tests du catalogue en échec ou bloqués sur une machine sans Codex Desktop | le routeur ne trouve pas le binaire `codex` pour connaître la version du client | installer Codex Desktop, ou définir `CODEX_CLIENT_VERSION` (voir [Installation](installation.md#adapter-à-une-autre-machine)) |
| `You've hit your session limit` | limite d’abonnement Claude | attendre la réinitialisation indiquée |
| Réponses très lentes | effort xhigh/max ou contexte très long | passer en high, ou repartir d’un nouveau chat |
| `Claude cannot read this message from …: that agent wrote it with an OpenAI model` | un parent OpenAI a confié une tâche à un sous-agent Claude ; OpenAI a chiffré la consigne | relancer l’enfant avec un modèle OpenAI, ou déléguer par le connecteur `claude_code` (voir [Sous-agents](fonctionnement-claude.md#sous-agents)) |
| `[Unreadable message: …]` dans un chat Claude | message intermédiaire d’un sous-agent OpenAI | normal : s’appuyer sur sa réponse finale, toujours lisible |
| `The encrypted content for item amsg_… could not be verified` pour un sous-agent OpenAI | routeur antérieur au correctif du 10/11 : la consigne en clair d’un parent Claude partait telle quelle vers OpenAI | mettre le relais à jour, puis `systemctl --user restart codex-model-router` |
| `collab spawn failed: agent thread limit reached` | limite d’agents actifs de Codex | attendre la fin d’un sous-agent, puis relancer |
| Sous-agents Claude qui attendent avant de démarrer | plus de requêtes Claude que `CODEX_CLAUDE_CONCURRENCY` (3 par défaut) | attendre, ou augmenter la valeur (voir [Installation](installation.md#adapter-à-une-autre-machine)) |
| `413 Payload Too Large: Maximum request body size … exceeded` | l’historique du chat, souvent alourdi par des captures d’écran, dépasse la taille acceptée par le routeur (256 Mo par défaut) | augmenter `CODEX_RELAY_MAX_BODY_MB` (voir [Installation](installation.md#adapter-à-une-autre-machine)) et redémarrer le routeur, ou ouvrir un nouveau chat |
| Commande d’un sous-agent OpenAI encore active après `interrupt_agent` | Codex interrompt le tour, pas les commandes lancées ; le relais n’arrête que celles des sous-agents Claude et Gemini | arrêter le processus à la main |
| Commande d’un sous-agent Claude encore active après `interrupt_agent` | routeur pas redémarré depuis la mise à jour, ou `CODEX_INTERRUPT_STOPS_COMMANDS=0` | `systemctl --user restart codex-model-router`, puis consulter le journal avec `journalctl --user -u codex-model-router` (ligne « interrupted sub-agent ») |

## Commandes utiles

```bash
systemctl --user status codex-model-router
journalctl --user -u codex-model-router -n 50
curl -s http://127.0.0.1:4012/health
codex-relays-check
cat ~/.codex/relay-guard/last-check.txt
CODEX_CLIENT_VERSION=0.167.0 ./scripts/run-tests.sh   # tests sur une machine sans Codex Desktop
```

