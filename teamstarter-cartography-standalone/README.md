# Teamstarter Cartographie, en fichiers

La cartographie IA d'une organisation dont le référentiel des rôles, processus et tâches (RPT)
est tenu en fichiers YAML. Pour chaque tâche, le référentiel dit si elle est automatisée,
assistée par une IA, faite à la main ou décidée par une personne, quelles données elle utilise et
ce qui la bloque. Il sert à choisir ce qui peut être confié ensuite à un agent IA, et les
connecteurs à activer pour qu'il ait ces données.

Dans ce mode, tout est un fichier : la configuration de l'organisation (`rpt-config.yaml`), les
cartes, les observations, les catalogues. Les cartes partent dans le dossier de réception de
l'organisation (Google Drive ou dépôt) ou à son adresse de réception, et l'équipe qui tient le
référentiel les fusionne, hors du plugin. Le plugin n'utilise pas le connecteur Teamstarter.

Une organisation dont la Cartographie est dans la plateforme Teamstarter installe
`teamstarter-cartography-saas` à la place. Les deux plugins portent des skills de même nom : ils
ne s'installent pas ensemble.

## Ce que fait le plugin

| Skill | Pour | Exemples de demandes |
|---|---|---|
| `ts-general-rpt-setup` | Mettre RPT en place dans l'organisation : écrire `rpt-config.yaml` et le texte à coller dans les instructions de Claude. Une fois par organisation | « Configure RPT pour ma boîte », « Mets en place RPT » |
| `ts-general-check-process-cartography` | Cartographier ses rôles, processus et tâches, ou ceux de son équipe, avec le niveau d'automatisation de chaque tâche, puis déposer la carte dans le dossier de réception | « Fais la carte de mes rôles », « Cartographie mon équipe », « Qu'est-ce que je pourrais automatiser ? » |
| `ts-general-data-crawl` | Décrire où sont les données de l'organisation, outil par outil (Drive, Notion, HubSpot, Slack, Gmail, Linear, Jira), sans lire leur contenu | « Cartographie nos données », « Où est notre donnée ? » |
| `ts-general-rpt-observe` | À la fin d'une tâche faite avec Claude, proposer la mise à jour de sa fiche (durée, outils, méthode, blocage) | « Mets à jour la fiche de cette tâche », « Ce bloqueur est levé » |
| `ts-general-evaluer-asset` | Dire que l'évaluation d'un skill contre les bonnes pratiques demande la Cartographie dans la plateforme Teamstarter : un référentiel en fichiers n'en a pas | « Évalue mon skill » |
| `ts-general-rpt-file` | Ranger le livrable d'une tâche là où sa fiche le dit, sous le bon nom | « Où je range ça ? », « Range ce fichier au bon endroit » |
| `ts-general-os-place` | Donner sa place dans l'OS à un contenu produit avec Claude : son entrée avec les données dont il est fait et son cycle de mise à jour, son dossier du Drive partagé, ce dossier décrit dans la carte des données | « Ça a sa place dans l'OS ? », « Inscris ça dans l'OS » |
| `ts-general-rpt-context` | Générer le skill de contexte de l'organisation pour un outil IA sans instructions d'organisation (ChatGPT), depuis son `rpt-config.yaml` | « Génère le skill de contexte RPT » |

## Comment ça marche

1. **Mise en place, une fois** : `ts-general-rpt-setup` écrit `rpt-config.yaml` avec la personne
   qui met RPT en place, le dépose à la racine du dossier de l'OS de l'organisation, et donne le
   texte à coller dans les instructions de Claude (le contexte global de l'organisation). Dans
   ChatGPT, `ts-general-rpt-context` génère depuis ce fichier le skill
   `<organisation>-rpt-context`, à installer à côté des autres.
2. **Cartographie** : la cartographie lit, avec votre accord, ce que vos connecteurs montrent de
   votre travail (agenda, e-mails envoyés, documents, tickets), vous interroge, vous fait valider
   la carte, la vérifie avec un script, vous montre un aperçu de tout ce qui sera envoyé, puis,
   après votre accord, la dépose dans le dossier de réception ou l'envoie à l'adresse de
   réception. La carte des données fait de même avec les noms des dossiers, fichiers, tables et
   canaux, leur taille et leur date de mise à jour, jamais leur contenu.
3. **Au fil du travail** : à la fin d'une tâche, `ts-general-rpt-file` range le livrable à
   l'endroit que dit sa fiche, et `ts-general-rpt-observe` propose la mise à jour de la fiche.
   Un contenu qui n'est le livrable d'aucune tâche passe par `ts-general-os-place`.

L'équipe qui tient le référentiel fusionne ensuite les cartes et les observations reçues. Les
consignes des skills sont écrites en anglais ; l'IA vous parle dans votre langue, et la carte est
écrite dans la langue de l'organisation.

## Ce dont vous avez besoin

- RPT mis en place dans l'organisation (`ts-general-rpt-setup`, puis le texte qu'il donne collé
  dans les instructions de Claude).
- Les connecteurs des outils où vous travaillez : Google Drive pour lire `rpt-config.yaml` et
  déposer la carte ; Gmail, Slack, Notion, HubSpot, Jira selon les cas. Sans connecteur Google
  Drive ni outil d'envoi d'e-mail, la carte vous est donnée en fichier, à déposer vous-même.
- L'exécution de code avec Python 3 et PyYAML, pour les scripts de vérification.

## Ce que le plugin lit, écrit et exécute

- **Aucun serveur déclaré.** Le plugin utilise les connecteurs que vous avez déjà activés dans
  l'outil IA, avec votre compte et votre accord.
- **Lecture** : pour la cartographie, agenda, e-mails envoyés, documents, tickets, canaux, en n'en
  retenant que les types, les fréquences et les volumes, jamais le texte d'un message ni le nom
  ou l'adresse d'un destinataire ; pour la carte des données, seulement des noms et des
  métadonnées ; le fichier `rpt-config.yaml` de l'organisation et les catalogues qu'il nomme.
- **Écriture**, après un aperçu de tout ce qui sera envoyé et votre accord : la carte déposée
  dans le dossier de réception (Google Drive) ou envoyée par e-mail à l'adresse de réception, une
  observation de fiche de tâche, un livrable rangé ou renommé, `rpt-config.yaml` déposé dans le
  dossier de l'OS, un contenu rangé dans le Drive partagé et la fiche de son entrée dans l'OS.
- **Scripts locaux**, sans accès réseau : `build_rpt.py` et `validate_rpt.py` vérifient une
  carte, une observation ou un `rpt-config.yaml` ; `preview_rpt.py` produit l'aperçu de ce qui
  sera envoyé et signale les données personnelles ; `check_datamap.py` vérifie la carte des
  données ; `rpt_i18n.py` porte leurs messages ; `build_context_skill.py` écrit le skill de
  contexte.

## Garde-fous

- Aucune carte, observation ou fichier n'est envoyé, créé ou déplacé sans un aperçu de ce qui
  part et votre accord.
- La carte des données ne lit que des noms et des métadonnées : aucun contenu de document, aucun
  message, aucun nom de client, aucun montant.
- Rien n'est inventé : une valeur inconnue est demandée, ou écrite « inconnue ».

## Support

Teamstarter, [product@teamstarter.co](mailto:product@teamstarter.co).

## Licence

Voir [LICENSE](LICENSE).
