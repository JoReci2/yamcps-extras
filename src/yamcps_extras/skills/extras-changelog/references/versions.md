# Évolutions du moteur yamcps

Version de référence documentée : **0.6.0** (à sa publication sur PyPI).
Ce repère ne désigne pas nécessairement la dernière version disponible. Cet historique synthétise
les changements utiles aux plugins ; il ne prétend pas reproduire chaque commit.
Les versions ci-dessous sont des releases du moteur, pas de yamcps-extras.

## Sommaire

- 0.6.0 — RAG sorti du moteur, points d’extension des plugins
- 0.5.0 — HTTP sécurisé, contrat versionné, kit de test et outillage
- 0.4.1 — logs et édition interactive
- 0.4.0 — secrets conditionnels
- 0.3.0 — backends RAG détenus par les plugins
- 0.2.0 — configuration et RAG intégrés
- 0.1.0 — socle initial

## 0.6.0 — RAG sorti du moteur, points d’extension des plugins

Changements incompatibles pour les plugins RAG (`api_version` reste 1) :

- `yamcps.rag`, `yamcps.RagConfig`, `yamcps.RagContext` et `yamcps.RagProvider` sont
  supprimés. La recherche documentaire est le plugin `yamcps-core-rag`
  (`yamcps_core_rag` reprend la bibliothèque à l’identique ; index SQLite compatibles).
- Un connecteur qui déclare encore `rag_config()` ou `configure_rag()` est refusé au
  chargement. Il publie désormais `rag_sources() -> Iterable[RagSource]`, lu par le
  connecteur `rag` qui expose `rag_search`, `rag_get_passage`, `rag_get_document`,
  `rag_status` et `rag_sources`.
- `yamcps models download` devient `yamcps rag models download` ; l’extra
  `yamcps[rag]` devient `yamcps-core-rag[embeddings]`.
- `rag_dir=` est retiré de `create_test_server()` et `assert_plugin_contract()` :
  utiliser la variable `YAMCPS_RAG_DIR` dans les tests.

Ajouts (hooks facultatifs, sans changement d’`api_version`) :

- `configure_peers(peers)` : vue en lecture seule des autres connecteurs chargés,
  appelée après leur configuration et avant `register()`.
- `doctor_checks() -> Iterable[Check]` : lignes propres au plugin dans `yamcps doctor`
  (`Check` et `Status` publics).
- Entry point `yamcps.cli` : commandes de premier niveau fournies par un plugin
  (`register(parser)` + `set_defaults(handler=...)`, `CommandError`).
- `yamcps.testing` : `run_cli(argv)` et `collect_doctor_checks(...)`.

Impact : relever les plugins à `yamcps>=0.6,<0.7` ; migrer les plugins RAG vers
`yamcps-core-rag` avant de les installer avec yamcps 0.6.

## 0.5.0 — HTTP sécurisé, contrat versionné, kit de test et outillage (3 décembre 2026)

Release stable publiée sur PyPI. La 0.4.2 n’a eu qu’une préversion
(`v0.4.2dev1`) : ses changements sont repris ici.

Changements incompatibles pour l’exploitation (aucun pour le contrat des plugins) :

- HTTP exige un token Bearer, y compris sur loopback ; le serveur ne démarre pas sans
  token dans le coffre. Le créer avec `yamcps secrets rotate-token` (affiché une fois,
  daté) ; `serve --token-max-age DAYS` avertit d’un token trop ancien (90 jours).
  Stdio ne demande pas de token. Un test HTTP de plugin doit créer un coffre de test
  avec un token et envoyer `Authorization: Bearer <token>`.
- `serve --ip` choisit l’adresse HTTP (`127.0.0.1` par défaut) ; `0.0.0.0` et `::`
  exigent `--allow-remote`, sinon code 2. Hors loopback, un avertissement rappelle HTTPS.
- Un en-tête `Origin` non loopback et non déclaré par `--allowed-origin` (répétable)
  reçoit `403 {"error": "invalid_origin"}`. Les clients MCP de bureau n’en envoient pas.
- `serve --verbose` est remplacé par `--debug` ; `--log-level`, `--log-rotation` et
  `--log-path` complètent la journalisation. Les logs vont sur stderr et dans le
  fichier obligatoire `~/.config/yamcps/yamcps.log` (rotation, cinq archives).
- `client-config` n’existe plus : `yamcps client` affiche la configuration MCP
  (`mcpServers` ou `vscode`, stdio ou HTTP) sans jamais afficher le token.

Plugins :

- `api_version = 1` sur la classe du connecteur déclare la version du contrat de
  chargement, vérifiée au chargement. Absente : chargé comme 1 avec un avertissement.
  Ignoré par yamcps < 0.5 : le déclarer ne demande pas de relever la borne basse.
  Publier aussi le mot-clé `yamcps-api-1` dans `pyproject.toml`.
- `yamcps.testing` (`assert_plugin_contract`, `create_test_server`, `connect`,
  `create_fake_vault`…) remplace les fixtures écrites à la main ; il exige
  `api_version` explicite et refuse les symlinks dans les skills. Les tests qui
  l’utilisent demandent `yamcps>=0.5`.
- `yamcps new-plugin <id>` génère un projet autonome `yamcps-<id>/` (dépendance
  `yamcps>=0.5.0,<0.6`, `api_version`, skill `<id>-use`, tests `yamcps.testing`).
- `yamcps connectors search | install | uninstall` cherche les wheels `yamcps-*` sur
  les index configurés pour pip et installe en gardant la version de yamcps en cours ;
  `connectors list` affiche la version d’API et la plage de yamcps de chaque plugin.
  Des bornes précises et le mot-clé `yamcps-api-<n>` rendent ce statut fiable.
- `yamcps doctor [--connector <id>]` vérifie Python, plugins, configs et secrets
  obligatoires, token HTTP et modèles RAG, avec une commande de correction.
- Bornes : un plugin qui déclare `yamcps<0.5` ne s’installe pas avec 0.5.0 ;
  relever la borne haute à `<0.6`. `--help` est en anglais ; `yamcps --version` existe.

Sources : [release v0.5.0](https://github.com/JoReci2/yamcps/releases/tag/v0.5.0),
[distribution 0.5.0](https://pypi.org/project/yamcps/0.5.0/),
[README](https://github.com/JoReci2/yamcps/blob/v0.5.0/README.md),
[contrat](https://github.com/JoReci2/yamcps/blob/v0.5.0/CONTRIBUTING.md).

## 0.4.1 — logs et édition interactive (28 octobre 2026)

- Aucun nouveau hook de connecteur ; les contrats de 0.4.0 restent compatibles.
- `yamcps serve --verbose` active DEBUG pour la hiérarchie `yamcps`, sur stderr ;
  sinon INFO. Utiliser `logging.getLogger("yamcps.connectors.<id>")` sans handler,
  niveau personnalisé ni propagation désactivée. L’API Python laisse la
  configuration des logs à l’hôte ; les logs ne sont pas des notifications MCP.
- Ne journaliser ni secrets, valeurs de configuration, arguments/résultats d’outils,
  corps HTTP, en-têtes d’authentification ni exceptions brutes, même en DEBUG.
  Le moteur ne peut pas assainir les messages arbitraires d’un plugin.
- `configs list` affiche déclarations, descriptions, défauts et valeurs stockées,
  sans résolution de l’environnement, injection de config ou collecte de secrets.
  La sortie redirigée est un TSV avec en-tête ; `NO_COLOR` est respecté.
- `configs edit` et `secrets edit` ouvrent un éditeur JSON dans un terminal.
  `Ctrl+S` enregistre ; `Ctrl+Q`/`Ctrl+C` annulent. Chaînes et clés normalisées,
  sans doublons ; secrets non vides et masqués. Retirer une clé supprime sa valeur.
- Avec `--connector`, la portée est l’ensemble exact des clés déclarées ; les clés
  inconnues et celles des autres connecteurs sont préservées. Sans sélection,
  l’édition globale permet de gérer les anciennes clés sans importer les plugins.
  `secrets edit` utilise le catalogue complet `required_secrets()`, y compris les
  secrets inactifs ; `secrets set` et le démarrage gardent la sélection conditionnelle.
- `ConfigStore.update` et `Vault.update` acceptent `remove` et `expected` :
  suppressions groupées et comparaison du snapshot sous verrou avant mutation.
  Les éditions sont atomiques ; conflit, annulation ou validation invalide ne
  réécrivent pas le fichier. Sans `expected`, la fusion existante reste compatible.
- Utiliser un moteur ≥0.4.1 pour ces commandes et paramètres ; le minimum 0.4.0
  reste suffisant pour un plugin utilisant seulement les secrets conditionnels.
  Redémarrer le serveur après modification ; ne pas recréer ces éditeurs dans le plugin.

Sources : [release v0.4.1](https://github.com/JoReci2/yamcps/releases/tag/v0.4.1),
[contrat et logs](https://github.com/JoReci2/yamcps/blob/v0.4.1/CONTRIBUTING.md),
[commandes CLI](https://github.com/JoReci2/yamcps/blob/v0.4.1/README.md).

## 0.4.0 — secrets conditionnels

- Nouveau hook synchrone facultatif
  `required_secrets_for_configs(configs: ConnectorConfigs) -> Iterable[SecretSpec]`.
  Il sélectionne un sous-ensemble sans doublon du catalogue `required_secrets()`.
- Résolution des configs avant sélection et résolution des secrets ; injection
  toujours `configure(secrets)` puis `configure_configs(configs)`. Ne pas dépendre
  de cette dernière dans le hook de sélection. Sans hook, comportement précédent.
- Les déclarations invalides et hooks async sont refusés. Toutes les sélections
  précèdent les demandes de secrets ; aucun appel réseau dans ces hooks.
- `secrets set` respecte les secrets actifs selon les configs ; un `--name` inactif
  est refusé. Une désactivation ne supprime pas les valeurs du coffre.
- Les outils et skills actifs restent filtrés par le plugin ; redémarrage requis.
- Dépendance des plugins utilisant ce contrat : `yamcps>=0.4.0,<0.5`.

Sources : [distribution 0.4.0](https://pypi.org/project/yamcps/0.4.0/),
[contrat et exemple](https://github.com/JoReci2/yamcps/blob/v0.4.0/CONTRIBUTING.md),
[implémentation](https://github.com/JoReci2/yamcps/blob/v0.4.0/src/yamcps/server.py).

## 0.3.0 — backends RAG détenus par les plugins

- `RetrievalIndex` expose le contrat structurel du backend ;
  `RagConfig(index_factory=...)` permet une factory détenue par le plugin.
- Factory et accès à l’index restent paresseux. Ne pas ouvrir `context.index` au
  démarrage ; le plugin possède la configuration de son backend et de son modèle.
- `Index(source_namespace=...)` et `Document(source_namespace=...)` permettent des
  citations propres au plugin. Exposer explicitement les ressources de sources.
- Ne pas présenter ces capacités comme nouvelles en 0.4.0 ; elles restent utilisables.

Sources : [contrat 0.3.0](https://github.com/JoReci2/yamcps/blob/v0.3.0/CONTRIBUTING.md),
[changements 0.2.0 → 0.3.0](https://github.com/JoReci2/yamcps/compare/v0.2.0...v0.3.0).

## 0.2.0 — configuration et RAG intégrés

- Configurations non secrètes via `ConfigSpec`, `ConnectorConfigs`,
  `required_configs()` et `configure_configs()` ; stockage JSON et CLI dédiée.
- RAG intégré dans `yamcps.rag`, injection facultative via `RagConfig` et
  `RagContext` ; aucun package `yamcps_rag_core` séparé à utiliser.
- Téléchargement explicite de modèles par CLI ; aucun téléchargement automatique
  au démarrage. L’extra `rag` fournit les dépendances sémantiques facultatives.
- Extraction des plugins métier dans des distributions autonomes ; ne pas importer
  leurs implémentations depuis le moteur. Version de distribution dérivée des tags Git.

Sources : [contrat 0.2.0](https://github.com/JoReci2/yamcps/blob/v0.2.0/CONTRIBUTING.md),
[changements 0.1.0 → 0.2.0](https://github.com/JoReci2/yamcps/compare/v0.1.0...v0.2.0).

## 0.1.0 — socle initial

- Découverte par entry points `yamcps.connectors` ; connecteur minimal avec `id`
  et `register(server)`, capacités facultatives pour secrets et skills.
- Composition de plugins et transports MCP stdio/HTTP ; préserver stdout en stdio.
- Les contrats ultérieurs de configuration, RAG et secrets conditionnels ne doivent
  pas être supposés disponibles sur cette version.

Source : [sources versionnées 0.1.0](https://github.com/JoReci2/yamcps/tree/v0.1.0).
