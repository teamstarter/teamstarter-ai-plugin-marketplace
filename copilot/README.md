# Plugins Teamstarter pour Microsoft 365 Copilot

Copilot Cowork, dans Microsoft 365 Copilot, ne lit pas un marketplace depuis GitHub et ne
connaît pas le dossier `.claude-plugin/`. Il prend un paquet d'app Microsoft 365 : un zip avec, à
sa racine, `manifest.json`, deux icônes et le dossier `skills/`. Ce dossier porte ce que ce
paquet a de propre à Copilot ; `python3 scripts/check_plugins.py --package` écrit le paquet.

## Où on en est

- Le paquet de `teamstarter-core` suit le schéma du manifeste 1.29 de Microsoft et les règles de
  validation de sa documentation. **Il n'a pas encore été importé dans un tenant Microsoft** :
  les étapes d'installation plus bas sont celles de la documentation, pas un parcours vérifié.
- Les deux icônes sont provisoires : le logo de l'app en 95 pixels, posé sans agrandissement sur
  un fond de 192 pixels, et sa silhouette en blanc pour l'icône de 32 pixels. À remplacer par les
  fichiers de la marque.
- `privacyUrl` et `termsOfUseUrl` pointent sur `https://teamstarter.co`, faute des vraies
  adresses. Le manifeste les exige : les remplacer avant de diffuser le paquet. Le script le
  rappelle à chaque `--package` tant que ce n'est pas fait.
- Les deux plugins de cartographie n'ont pas de paquet Copilot : leur skill
  `ts-general-check-process-cartography` fait plus de 90 000 caractères, et Copilot a refusé, à
  l'import d'un skill seul, un `SKILL.md` de plus de 30 000.

## Ce que le script écrit

| Fichier, dans `dist/copilot/` | Pour |
|---|---|
| `teamstarter-core.zip` | Le plugin : manifeste, icônes, les skills et le connecteur Teamstarter. |
| `skills/teamstarter-core/<skill>.zip` | Un skill seul, `SKILL.md` à la racine du zip, sans connecteur. |

`dist/` n'est pas versionné.

## Ce dossier

`copilot/<plugin>/` donne un paquet Copilot au plugin de ce nom. Un plugin sans dossier ici n'en a
pas.

| Fichier | Contenu |
|---|---|
| `manifest.json` | La partie du manifeste écrite à la main : `id`, éditeur et ses adresses, noms, description courte (80 caractères au plus), couleur, et le nom et la description de chaque connecteur. |
| `color.png` | Icône en couleur, 192 × 192. |
| `outline.png` | Icône en silhouette blanche sur fond transparent, 32 × 32. |

Le script complète le manifeste : la version vient de `plugin.json`, la description longue de
`marketplace.json`, la liste des skills du dossier `skills/` du plugin, l'adresse de chaque
connecteur de `.mcp.json`. Il refuse une clé qu'il n'attend pas, parce que le schéma de Microsoft
refuse toute clé qu'il ne définit pas.

**L'`id` ne change jamais.** C'est lui qui fait d'un nouveau zip une mise à jour du plugin déjà
installé, et non un second plugin. Pour une nouvelle version, monter la version dans `plugin.json`
et `marketplace.json`, comme pour les autres outils.

## Ce qui diffère du plugin pour Claude

- **30 000 caractères par `SKILL.md`.** À l'import d'un skill seul, Copilot refuse au-delà
  (« Skill instructions must not exceed 30000 characters ») ; sa documentation ne donne pas ce
  chiffre, et rien ne dit encore s'il vaut pour un paquet de plugin. Le script l'applique aux
  deux, par précaution. `ts-general-creer-skill`
  en fait plus de 50 000 : dans le paquet Copilot seulement, le détail de ses étapes 1 à 8 part
  mot pour mot dans `references/etapes-1-a-4.md` et `references/etapes-5-a-8.md`, et `SKILL.md`
  demande de lire celui d'une étape avant de l'exécuter. La source, que Claude et ChatGPT lisent,
  ne change pas. Le découpage est décrit dans `COPILOT_SPLITS` du script, par les titres où il
  coupe : si l'un de ces titres change dans `SKILL.md`, le script s'arrête sur une erreur qui le
  nomme.
- **Le connecteur est dans le manifeste**, pas dans `.mcp.json`. Il y est déclaré par sa seule
  adresse, sans réglage d'authentification : le serveur Teamstarter accepte l'enregistrement
  dynamique de client OAuth, et Cowork crée alors le client lui-même. Cela ne vaut que pour
  Cowork. Copilot Chat demande un client OAuth enregistré à l'avance, déclaré dans le manifeste
  par un objet `authorization` de type `OAuthPluginVault`.
- **Limites par paquet** : 20 skills, 10 connecteurs ; par skill, 20 fichiers annexes de 5 Mo au
  plus, 10 Mo en tout. Le script les vérifie.

## Installer dans Copilot

Il faut une licence Microsoft 365 Copilot par utilisateur. Les plugins personnalisés ne sont pas
pris en charge dans Cowork sur mobile.

- **Pour soi, ou pour quelques personnes.** Dans Cowork : Plugins → Add → Upload, choisir
  `teamstarter-core.zip`. Puis l'icône Share du plugin pour choisir qui l'a, et Publish.
- **Pour l'organisation.** Un administrateur (rôle AI Administrator ou Global Administrator) :
  centre d'administration Microsoft 365 → Manage apps → Upload custom app → « … » → Add agent,
  puis le zip. Le plugin apparaît dans Cowork, sous Sources & Skills → Plugins → Discover. Un
  plugin déployé par un administrateur est désactivé par défaut : chaque utilisateur l'active.
  Un plugin qui porte un connecteur demande le consentement de l'administrateur.
- **Un skill seul.** Dans Cowork, filtre Skills → Add → Upload, un zip de
  `skills/teamstarter-core/` à la fois. Un skill importé seul n'apporte pas le connecteur.

Chaque membre connecte ensuite le connecteur Teamstarter une fois, avec son compte Teamstarter :
la page de consentement fait choisir l'organisation et le niveau d'accès (lecture, ou lecture et
écriture).

## À vérifier au premier import

- La connexion au connecteur, puis une lecture (« où en sont mes projets ») et une écriture (un
  brouillon de projet).
- Que Copilot ouvre bien les fichiers `references/etapes-…` de `ts-general-creer-skill` au moment
  de dérouler une étape.
- Les confirmations : Cowork en demande une avant chaque appel d'un tool que le serveur n'annonce
  pas en lecture seule (`readOnlyHint`).

## Sources

- [Build plugins for Copilot Cowork](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-plugin-development)
- [Cowork plugins](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-plugins)
- [Manage plugins for Copilot Cowork](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-manage-plugins)
- [Schéma du manifeste 1.29](https://developer.microsoft.com/json-schemas/teams/v1.29/MicrosoftTeams.schema.json)
