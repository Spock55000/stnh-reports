# Cómo informar de un error

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · Español · [Italiano](it.md) · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Traducido con IA, sin revisión de un hablante nativo.*

Solo necesitas una cuenta gratuita de GitHub.

1. Mira primero la [vista general](https://spock55000.github.io/stnh-reports/). Busca el ID del evento, la clave o una palabra del texto. ¿Ya está tu error? Ábrelo en GitHub y pon un 👍, o añade un comentario si sabes algo más. No escribas un informe nuevo, por favor.
2. Abre [**Nuevo informe**](https://spock55000.github.io/stnh-reports/new.html) y elige **Error** o **Sugerencia**. Mientras escribes, la página muestra informes parecidos. Al final abre GitHub con tu texto; allí añades imágenes y archivos y haces clic en **Create**. Los planes de prueba y los formularios de GitHub están [aquí](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Rellena el formulario, en inglés, por favor. Solo son obligatorios los campos con una estrella roja.
   - **Mod version:** tu versión con su edición: `release` (versión normal) o `beta`. ¿No está en la lista? Elige **other (release)** u **other (beta)** y escríbela en el campo siguiente.
   - **Tags:** las mismas etiquetas que en el foro de Discord, puedes elegir varias
   - **Summary:** una o dos frases
   - **Problem:** pasos numerados y después lo que ocurre
   - **Cause** (causa) y **Suggested fix** (solución propuesta): solo si las conoces
   - **Screenshots:** haz clic en el campo y pulsa **Ctrl + V**
   - **Attachments:** abre [Archivos para tu informe](https://spock55000.github.io/stnh-reports/files.html), elige tus archivos y arrastra el nuevo `.zip` al campo. La página quita los nombres. Necesitamos `error.log` y, si el problema es de eventos, también `game.log`, ambos de `Documents/Paradox Interactive/Stellaris/logs`.
   - **¿Se cerró el juego?** Entonces necesitamos la carpeta más reciente de `Documents/Paradox Interactive/Stellaris/crashes`, en la misma página. No subas nunca `minidump.dmp`, puede contener tu cuenta.
   - **Save game:** indica cuáles tienes. Puedes enviar una con la misma página.
4. Haz clic en **Create**. En uno o dos minutos el informe aparece en la vista general.

**Aquí todo es público.** Nada de nombres reales ni rutas con tu nombre de usuario; partidas guardadas solo sin nombres de jugadores.

## Qué significan los colores

| Color | Estado | Significado |
|---|---|---|
| ● naranja oscuro | Open | Nuevo, nadie lo ha mirado todavía |
| ◉ amarillo | Seen | Un desarrollador lo ha visto, aún no hay decisión |
| ◉ amarillo | Confirmed | El error existe, aún no hay decisión |
| ? azul oscuro | Question | El equipo tiene una pregunta, responde en los comentarios |
| → azul claro | To be Fixed | El equipo quiere corregirlo |
| → azul claro | Fixed in Dev | Corregido por los desarrolladores, aún no está en la versión de los jugadores |
| → azul claro | Pending Beta Testing | Vuelve a probar en la beta y comenta |
| ◐ morado | Partly Fixed | El error ha desaparecido en algunos casos y sigue en otros |
| ✓? verde claro | Tester Says Fixed | Un probador ya no ve el error, el equipo aún no lo ha cerrado |
| ✓ verde | Fixed | Resuelto, con fecha y versión |
| ✗ burdeos | Working as Intended | No es un error, está hecho así a propósito |
| ✗ burdeos | User Error | No es un error del mod |
| ✗ burdeos | Rejected | No se cambiará |
| = gris | Duplicate | Ya informado, consulta el informe enlazado |

**¿Demasiado color?** Encima de la lista puedes cambiar de *Vista: colorida* a *Vista: sobria*. Solo vale para ti y en este navegador.

## Para testers

**Volver a comprobar:** este filtro muestra informes abiertos de versiones anteriores. Si ves alguno en la versión más reciente, o ya no aparece, escribe un comentario.

**¿Has probado una corrección?** Escribe un comentario que empiece por `works now` (ya funciona) o `still there` (sigue ahí), si quieres con la versión. La vista general los cuenta. Tras una corrección, `works now` pone el informe en verde claro. Ambos en un mismo comentario, por ejemplo para dos mapas, lo ponen en morado. Sigue abierto hasta que el equipo lo cierre.

**Planes de prueba:** los desarrolladores indican puntos que comprobar. Responde con un comentario, una línea por punto: `1.1 ok`, `1.1 bug lo que ocurrió` (en inglés) o `1.1 skip` (no se puede probar). `Taking: 1.1` dice a los demás que estás probando un punto, `Giving back: 1.1` lo libera.

**La IA es una herramienta, no una prueba.** ¿Una IA encontró el error? Mira primero en el juego. Si no puedes, elige «Lo dice una IA o una herramienta» en «Encontrado por». El informe recibe una marca y queda debajo de los demás hasta que alguien lo compruebe.

**¿Usas la herramienta A.R.G.U.S.?** Puede enviar el informe ella misma, [así se hace](https://spock55000.github.io/stnh-reports/argus.html).

GitHub te avisa por correo o con la campana cuando alguien responde.
