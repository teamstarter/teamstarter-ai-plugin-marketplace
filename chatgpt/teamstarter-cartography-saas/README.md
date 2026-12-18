# Teamstarter Cartographie, dans la plateforme

La Cartographie IA d'une organisation qui l'a dans la plateforme Teamstarter (application
« Cartographie », à l'adresse `/<tag>/cartography` de l'organisation). Pour chaque tâche, la
Cartographie dit si elle est automatisée, assistée par une IA, faite à la main ou décidée par une
personne, quelles données elle utilise et ce qui la bloque.

Dans ce mode, les cartes restent des fichiers au format rpt/v1, mais tout passe par le connecteur
MCP Teamstarter, jamais par un Drive :

- les réglages de l'organisation et ses catalogues (départements, outils, sources de données,
  objectifs, politique IA) sont lus dans la plateforme ;
- une carte de travail ou une carte des données est déposée dans la Cartographie, en votre
  nom : la plateforme l'intègre dans la minute, et vous la lisez dans « Ma carte » ; ce qu'elle
  ne peut pas trancher seule attend un administrateur de la Cartographie ;
- une observation sur une tâche est déposée de la même façon et attend la décision d'un
  administrateur ;
- la mise à jour d'une tâche part de vos dépôts, lus dans la plateforme.

Ce qui n'existe plus dans ce mode : le fichier `rpt-config.yaml` sur un Drive et le skill qui
l'écrit (la Cartographie se règle dans son administration), le skill de contexte pour ChatGPT (le
connecteur porte le contexte de l'organisation), le dossier de réception, l'archive des cartes
fusionnées, l'explorateur et la fusion à la main.

Une organisation dont le référentiel est tenu en fichiers installe
`teamstarter-cartography-standalone` à la place. Les deux plugins portent des skills de même
nom : ils ne s'installent pas ensemble.

## Ce que fait le plugin

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-check-process-cartography` | Cartographier ses rôles, processus et tâches, ou ceux de son équipe, puis déposer la carte dans la Cartographie ; mettre une tâche à jour ; suivre un prompt copié depuis la page (« C'est déjà fait », « Corriger », « C'est levé », « Signaler un bloqueur ») | « Fais la carte de mes rôles », « Mets ma carte à jour », un prompt qui finit par « dépose-la dans Teamstarter » |
| `ts-general-data-crawl` | Décrire où sont les données de l'organisation, outil par outil (Drive, Notion, HubSpot, Slack, Gmail, Linear, Jira), sans lire leur contenu, puis déposer la carte des données dans la Cartographie | « Cartographie nos données », « Où est notre donnée ? » |
| `ts-general-rpt-observe` | À la fin d'une tâche faite avec Claude, proposer la mise à jour de sa fiche, déposée dans la Cartographie après votre accord | « Mets à jour la fiche de cette tâche », « Ce bloqueur est levé » |
| `ts-general-evaluer-asset` | Évaluer un skill de la Cartographie contre les bonnes pratiques qui s'appliquent à lui (outil `list-good-practices`), répondre à ce que ses fichiers prouvent, déposer les réponses après votre accord | « Évalue mon skill relance-devis », le prompt de « Évaluer avec mon assistant » |
| `ts-general-rpt-file` | Ranger le livrable d'une tâche là où sa fiche le dit, la fiche étant lue dans la Cartographie | « Où je range ça ? », « Range ce fichier au bon endroit » |
| `ts-general-os-place` | Donner sa place à un contenu produit avec Claude : son dossier, trouvé dans la carte des données de la Cartographie, et ce dossier déposé dans la carte des données ; pour un artefact publié, l'entrée du registre des artefacts, écrite et remise au responsable de la Cartographie, seul à pouvoir la déposer | « Ça a sa place dans l'OS ? », « Range ce fichier » |

## Ce dont vous avez besoin

- Un compte Teamstarter dans une organisation où la Cartographie est ouverte.
- Le connecteur Teamstarter, connecté une fois avec ce compte, en lecture et écriture : son
  adresse est dans votre profil de la plateforme, panneau « Claude ». L'administrateur de la
  Cartographie doit avoir ouvert le connecteur aux membres (réglages de la Cartographie).
- Les connecteurs des outils où vous travaillez, pour que la cartographie lise votre travail et
  que le livrable soit rangé (Google Drive, Gmail, Slack, Notion, HubSpot, Jira selon les cas).
- L'exécution de code avec Python 3 et PyYAML, pour les scripts de vérification. Sans elle, la
  plateforme vérifie la carte au dépôt et rend ses erreurs.

Sans le connecteur, une carte de travail ou une carte des données vous est donnée en fichier, à
déposer vous-même dans « Ma carte » (« Déposer un fichier ») ; une observation n'est pas envoyée,
et le skill dit comment connecter le connecteur.

## Ce que le plugin lit, écrit et exécute

- **Un seul serveur déclaré** : le serveur MCP Teamstarter, `https://app.teamstarter.co/mcp`
  (HTTP, authentification OAuth avec votre compte Teamstarter).
- **Lecture dans la Cartographie** : ses réglages, ses catalogues, vos dépôts et ce que
  l'intégration en a fait, les fiches de vos tâches, les emplacements de la carte des données.
- **Écriture dans la Cartographie**, après un aperçu de tout ce qui sera envoyé et votre accord :
  le dépôt d'une carte de travail, d'une carte des données ou d'une observation. C'est la seule
  écriture ouverte au connecteur : rien n'est tranché ni corrigé directement.
- **Vos autres connecteurs**, avec votre accord : la lecture de votre travail pour la
  cartographie (types, fréquences, volumes, jamais le texte d'un message) et des noms et
  métadonnées pour la carte des données ; le rangement d'un livrable dans le dossier que dit sa
  fiche.
- **Scripts locaux** : `build_rpt.py` et `validate_rpt.py` vérifient une carte ou une
  observation, `preview_rpt.py` produit l'aperçu et signale les données personnelles,
  `check_datamap.py` vérifie la carte des données, `partial_rpt.py` écrit la carte d'une seule
  tâche. `deposit_rpt.py` dépose une carte avec un jeton personnel, dans un terminal où le
  connecteur n'est pas disponible ; c'est le seul script qui contacte la plateforme.

## Garde-fous

- Aucune carte ni observation n'est déposée, et aucun fichier n'est créé ou déplacé, sans un
  aperçu de ce qui part et votre accord.
- La carte des données ne lit que des noms et des métadonnées : aucun contenu de document, aucun
  message, aucun nom de client, aucun montant.
- Une carte refusée par la plateforme vous est montrée avec ses erreurs, corrigée, puis
  redéposée après un nouvel accord.

## Support

Teamstarter, [product@teamstarter.co](mailto:product@teamstarter.co).

## Licence

Voir [LICENSE](LICENSE).
