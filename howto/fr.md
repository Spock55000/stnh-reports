# Comment signaler un bug

[English](../HOWTO.md) · [Deutsch](de.md) · Français · [Español](es.md) · [Italiano](it.md) · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Traduit par une IA, non relu par un locuteur natif.*

Il vous faut seulement un compte GitHub gratuit.

1. Regardez d'abord la [vue d'ensemble](https://spock55000.github.io/stnh-reports/). Cherchez l'ID de l'événement, la clé ou un mot du texte. Votre bug y est déjà ? Ouvrez-le sur GitHub et mettez un 👍, ou ajoutez un commentaire si vous en savez plus. Merci de ne pas créer de nouveau rapport.
2. Ouvrez [**Nouveau rapport**](https://spock55000.github.io/stnh-reports/new.html) et choisissez **Bug** ou **Suggestion**. Pendant la saisie, la page montre des rapports semblables. À la fin, elle ouvre GitHub avec votre texte ; vous y ajoutez des images et des fichiers, puis cliquez sur **Create**. Les plans de test et les formulaires de GitHub sont [ici](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Remplissez le formulaire, en anglais s'il vous plaît. Seuls les champs avec une étoile rouge sont obligatoires.
   - **Mod version :** votre version avec son édition : `release` (version normale) ou `beta`. Absente de la liste ? Choisissez **other (release)** ou **other (beta)** et écrivez-la dans le champ suivant.
   - **Tags :** les mêmes que sur le forum Discord, plusieurs choix possibles
   - **Summary :** une ou deux phrases
   - **Problem :** des étapes numérotées, puis ce qui se passe
   - **Cause** et **Suggested fix** (correction proposée) : seulement si vous les connaissez
   - **Screenshots :** cliquez dans le champ et appuyez sur **Ctrl + V**
   - **Attachments :** ouvrez [Fichiers pour votre rapport](https://spock55000.github.io/stnh-reports/files.html), choisissez vos fichiers et glissez le nouveau `.zip` dans le champ. La page retire les noms. Il nous faut `error.log`, et aussi `game.log` pour les problèmes d'événements, tous deux dans `Documents/Paradox Interactive/Stellaris/logs`.
   - **Plantage ?** Il nous faut alors le dossier le plus récent de `Documents/Paradox Interactive/Stellaris/crashes`, sur la même page. N'envoyez jamais `minidump.dmp`, il peut contenir votre compte.
   - **Save game :** indiquez lesquelles vous avez. Vous pouvez en envoyer une avec la même page.
4. Cliquez sur **Create**. Après une ou deux minutes, le rapport apparaît dans la vue d'ensemble.

**Tout ici est public.** Pas de vrais noms, pas de chemins contenant votre nom d'utilisateur, des sauvegardes uniquement sans noms de joueurs.

## Signification des couleurs

| Couleur | Statut | Signification |
|---|---|---|
| ● orange foncé | Open | Nouveau, personne ne l'a encore regardé |
| ◉ jaune | Seen | Un développeur l'a vu, rien n'est encore décidé |
| ◉ jaune | Confirmed | Le bug existe, rien n'est encore décidé |
| ? bleu foncé | Question | L'équipe a une question, répondez dans les commentaires |
| → bleu clair | To be Fixed | L'équipe veut le corriger |
| → bleu clair | Fixed in Dev | Corrigé par les développeurs, pas encore dans la version des joueurs |
| → bleu clair | Pending Beta Testing | Retestez dans la bêta et commentez |
| ◐ violet | Partly Fixed | Le bug a disparu dans certains cas et persiste dans d'autres |
| ✓? vert clair | Tester Says Fixed | Un testeur ne voit plus le bug, l'équipe ne l'a pas encore clos |
| ✓ vert | Fixed | Résolu, avec date et version |
| ✗ bordeaux | Working as Intended | Pas un bug, c'est voulu |
| ✗ bordeaux | User Error | Pas un bug du mod |
| ✗ bordeaux | Rejected | Ne sera pas modifié |
| = gris | Duplicate | Déjà signalé, voir le rapport lié |

**Trop de couleurs ?** Au-dessus de la liste, passez de *Affichage : coloré* à *Affichage : sobre*. Ce choix ne vaut que pour vous, dans ce navigateur.

## Pour les testeurs

**À vérifier de nouveau :** ce filtre montre les rapports ouverts d'anciennes versions. Si vous en voyez un dans la version la plus récente, ou plus du tout, écrivez un commentaire.

**Vous avez testé une correction ?** Écrivez un commentaire qui commence par `works now` (ça marche) ou `still there` (toujours là), avec la version si possible. La vue d'ensemble les compte. Après une correction, `works now` colore le rapport en vert clair. Les deux dans un même commentaire, par exemple pour deux cartes, le colorent en violet. Il reste ouvert jusqu'à ce que l'équipe le ferme.

**Plans de test :** les développeurs listent des points à vérifier. Répondez par un commentaire, une ligne par point : `1.1 ok`, `1.1 bug ce qui s'est passé` (en anglais) ou `1.1 skip` (impossible à tester). `Taking: 1.1` dit aux autres que vous testez un point, `Giving back: 1.1` le libère.

**L’IA est un outil, pas une preuve.** Une IA a trouvé le bug ? Regarde d’abord dans le jeu. Si ce n’est pas possible, choisis « Une IA ou un outil le dit » sous « Trouvé par ». Le rapport reçoit alors une marque et reste sous les autres jusqu’à ce que quelqu’un l’ait vérifié.

**Vous utilisez l'outil A.R.G.U.S. ?** Il peut envoyer le rapport lui-même, [voici comment](https://spock55000.github.io/stnh-reports/argus.html).

GitHub vous prévient par e-mail ou par la cloche quand quelqu'un répond.
