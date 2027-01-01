# Como relatar um bug

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Italiano](it.md) · Português (Brasil) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Traduzido com IA, sem revisão de um falante nativo.*

Você só precisa de uma conta gratuita no GitHub.

1. Veja primeiro a [visão geral](https://spock55000.github.io/stnh-reports/). Procure o ID do evento, a chave ou uma palavra do texto. Seu bug já está lá? Abra-o no GitHub e deixe um 👍, ou escreva um comentário se souber mais. Por favor, não crie um novo relato.
2. Abra [**Novo relato**](https://spock55000.github.io/stnh-reports/new.html) e escolha **Bug** ou **Sugestão**. Enquanto você digita, a página mostra relatos parecidos. No final ela abre o GitHub com o seu texto; lá você adiciona imagens e arquivos e clica em **Create**. Os planos de teste e os formulários do próprio GitHub estão [aqui](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Preencha o formulário, em inglês, por favor. Só os campos com estrela vermelha são obrigatórios.
   - **Mod version:** sua versão com a edição: `release` (versão normal) ou `beta`. Não está na lista? Escolha **other (release)** ou **other (beta)** e escreva no campo seguinte.
   - **Tags:** as mesmas do fórum do Discord, você pode escolher várias
   - **Summary:** uma ou duas frases
   - **Problem:** passos numerados e depois o que acontece
   - **Cause** (causa) e **Suggested fix** (correção sugerida): só se você souber
   - **Screenshots:** clique no campo e pressione **Ctrl + V**
   - **Attachments:** abra [Arquivos para o seu relato](https://spock55000.github.io/stnh-reports/files.html), escolha os arquivos e arraste o novo `.zip` para o campo. A página remove os nomes. Precisamos de `error.log` e, em problemas com eventos, também de `game.log`, ambos de `Documents/Paradox Interactive/Stellaris/logs`.
   - **O jogo travou?** Então precisamos da pasta mais recente de `Documents/Paradox Interactive/Stellaris/crashes`, na mesma página. Nunca envie `minidump.dmp`, ele pode conter a sua conta.
   - **Save game:** diga quais você tem. Você pode enviar um pela mesma página.
4. Clique em **Create**. Em um ou dois minutos o relato aparece na visão geral.

**Tudo aqui é público.** Nada de nomes reais ou caminhos com seu nome de usuário; jogos salvos só sem nomes de jogadores.

## O que as cores significam

| Cor | Status | Significado |
|---|---|---|
| ● laranja escuro | Open | Novo, ninguém olhou ainda |
| ◉ amarelo | Seen | Um desenvolvedor viu, nada decidido ainda |
| ◉ amarelo | Confirmed | O bug existe, nada decidido ainda |
| ? azul escuro | Question | A equipe tem uma pergunta, responda nos comentários |
| → azul claro | To be Fixed | A equipe quer corrigir |
| → azul claro | Fixed in Dev | Corrigido pelos desenvolvedores, ainda não na versão dos jogadores |
| → azul claro | Pending Beta Testing | Teste novamente na beta e comente |
| ◐ roxo | Partly Fixed | O erro sumiu em alguns casos e continua em outros |
| ✓? verde claro | Tester Says Fixed | Um testador não vê mais o erro, a equipe ainda não o encerrou |
| ✓ verde | Fixed | Resolvido, com data e versão |
| ✗ vinho | Working as Intended | Não é um bug, é assim de propósito |
| ✗ vinho | User Error | Não é um bug do mod |
| ✗ vinho | Rejected | Não será alterado |
| = cinza | Duplicate | Já relatado, veja o relato vinculado |

**Colorido demais?** Acima da lista você pode mudar de *Visual: colorido* para *Visual: discreto*. Vale só para você e neste navegador.

## Para testadores

**Verificar novamente:** este filtro mostra relatos abertos de versões mais antigas. Se você vir um deles na versão mais recente, ou se ele não acontecer mais, escreva um comentário.

**Testou uma correção?** Escreva um comentário que comece com `works now` (funciona agora) ou `still there` (ainda acontece), de preferência com a versão. A visão geral faz a contagem. Depois de uma correção, `works now` deixa o relato verde claro. Os dois no mesmo comentário, por exemplo para dois mapas, deixam o relato roxo. Ele continua aberto até a equipe encerrá-lo.

**Planos de teste:** os desenvolvedores listam pontos a verificar. Responda com um comentário, uma linha por ponto: `1.1 ok`, `1.1 bug o que aconteceu` (em inglês) ou `1.1 skip` (não dá para testar). `Taking: 1.1` diz aos outros que você está testando um ponto, `Giving back: 1.1` o libera.

**IA é uma ferramenta, não uma prova.** Uma IA encontrou o bug? Olhe primeiro no jogo. Se não der, escolha “Uma IA ou ferramenta disse” em “Encontrado por”. O relato recebe uma marca e fica abaixo dos outros até alguém verificar.

**Você usa a ferramenta A.R.G.U.S.?** Ela mesma pode enviar o relato, [veja como](https://spock55000.github.io/stnh-reports/argus.html).

O GitHub avisa por e-mail ou no sino quando alguém responde.
