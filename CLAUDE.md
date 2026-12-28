# Brief learning

App web gratuita que cada mañana resume las noticias y enseña economía, finanzas e IA. La usan el dueño y sus amigos en iPhone, Android y ordenador, sin cuenta y sin conexión.

Estado a 28 de diciembre de 2026. Si algo no coincide con el código o con la tarea diaria, manda lo que haya allí.

> Si eres la tarea diaria «Briefing diario»: sigue tus propias instrucciones. Solo cambias `edition.json`. Lo demás de este archivo es para quien modifica la app.

## Cómo trabajar con el dueño

- Háblale en español claro, sin tecnicismos, y ve al grano.
- **Ningún gasto.** Avisa antes de cualquier paso que pueda costar dinero y espera su sí. Tampoco fuentes de datos de pago.
- Los fallos: arréglalos y publícalos. Los cambios de aspecto o las funciones grandes: enséñale capturas antes y espera su sí.
- No satures la app ni la hagas parecer hecha por una IA. Lo nuevo va dentro de lo que ya existe, sin más pestañas.
- Prueba cada cambio y di qué no has podido comprobar. Su móvil es un iPhone 11.
- Este repositorio es público, incluido este archivo: nada de datos personales, claves ni contraseñas.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Web pública (la importante) | https://arturoojedambu.github.io/brief-learning/ |
| Código | Este repositorio, rama `main`. GitHub Pages publica solo cada cambio, en 1-2 minutos |
| Copia en Claude | https://claude.ai/artifact/DVibvymfKqZR1DR66sfAxy (pública) |
| Tarea diaria | Tarea programada «Briefing diario», 6:15 de Madrid. Se ve en claude.ai/code/routines o con `/schedule list` |
| Memoria | Base de datos de la copia en Claude: `ed/today` (edición), `mem/hilos` (noticias en curso y, en `historias`, las piezas de Historia ya publicadas), `mem/balance` (aciertos y fallos) |

El dashboard antiguo «Briefing diario» está abandonado: ni se actualiza ni se borra.

## Cómo está hecha

- `index.html`: toda la app (diseño y funcionamiento) en un archivo, sin librerías ni paso de compilación.
- `edition.json`: el contenido del día. La tarea lo sustituye cada mañana.
- `sw.js`: abre la app sin conexión. Con red, siempre gana lo más nuevo.
- `manifest.webmanifest`, `icono-*.png`, `portada.png`, `fonts/`: instalación, vista previa del enlace y letras propias.
- `pruebas/`: comprobaciones automáticas. No forman parte de la app.
- La copia en Claude lleva el mismo diseño, pero sin la tarjeta de instalar ni el aviso de IA, y toma las letras de Google Fonts. **No copies un `index.html` encima del otro**: aplica el mismo cambio a los dos.

Secciones: **Hoy**, **Noticias**, **Finanzas** (Mercado y Mis valores) e **IA**.

- **Historia**: bloque en Hoy, entre las breves y «Hoy aprendes», con 3 piezas al día (campo `historia`). Las que se parecen de verdad a una noticia de hoy se enlazan con ella en los dos sentidos y dicen en qué se parecen y en qué no. Si no hay parecido, «Un día como hoy». Sin el campo, el bloque no aparece.
- **Mis valores**: buscador de 183 empresas (`const CATALOGO`, con `SECTOR`) que entiende erratas. Cada ficha explica cómo gana dinero. Precio y gráfico, solo de las que están en `valores.lista`. La «tesis» se revisa a los 3 meses.
- **Tu país**: cada persona elige. Los países son las claves de `paises`, hoy Chile y Honduras. Para añadir uno hacen falta tres cosas con el mismo nombre: `paises`, `mercados` y una noticia con esa `cat`. La tarea prepara cada día los que encuentra en la edición anterior. Cada país suma hasta 5 consultas web al día; mejor no pasar de 4 o 5.
- **¿Acertamos?**: comprueba a los 7 días si las lecturas de mercado se cumplieron.
- Lo que elige cada persona (`brief-valores`, `brief-pais`, `brief-instalar`) se guarda solo en su dispositivo.

## Decisiones tomadas

- **Aspecto**: editorial, paleta Teja. Papel `#F7F4EE`, tinta `#1A1A1A`, acento `#8A2B12`; en oscuro `#151412`, `#EEE9E0` y `#E59576`. Newsreader para títulos e IBM Plex Sans para el resto.
- **Audio**: probado y descartado por ahora. Está oculto en el código. No ofrecerlo salvo que lo pida.
- **Noticias**: fuentes originales, dos orígenes distintos en las principales y titulares que no afirmen lo que está sin confirmar.
- **Sin recomendaciones de inversión.**

## Errores ya cometidos: no repetir

1. `light-dark()`, `color-mix()` y `oklch()` dejan la app negra y con textos mezclados en iPhone sin actualizar. Usa variables con `@media (prefers-color-scheme:dark)`.
2. **Si corriges una edición ya publicada, cambia también `actualizado`** (hora UTC). Si no, los móviles que ya la guardaron no cogen lo nuevo.
3. Anima solo `transform` y `opacity`. Los desenfoques y sombras animados van a tirones en un iPhone 11.
4. Navegación: `openStory`, `closeStory` y `setTab` comparten un sistema (`lleva`, `pila`, `historia`). El gesto de volver, el botón «atrás» y «Reducir movimiento» dependen de él. No añadas otro gesto por separado.
5. La caché usa el prefijo `brief-` porque otras webs comparten el dominio.
6. Precios: solo tablas con fecha. Una lista sin fecha dio un dato falso de ASML. Alpha Vantage gratis permite 25 consultas al día y no cubre Madrid. Financial Datasets es de pago: no usarlo.
7. Las páginas pueden llegar en copia antigua: comprueba siempre la última fecha.

## Cómo hacer un cambio

1. `git pull` antes de empezar y otra vez antes de publicar: la tarea sube una edición cada mañana.
2. Haz el cambio y pasa las dos pruebas (unos 3 minutos en total):

   ```
   python3 pruebas/pruebas-pantallas.py
   python3 pruebas/pruebas-movimiento.py
   ```

   Terminan en `TODO BIEN` o dicen qué falla. En un ordenador, la primera vez: `python3 -m pip install playwright pillow` y `python3 -m playwright install chromium`. La de pantallas usa la edición de hoy y deja dos capturas en la carpeta temporal; la de movimiento usa `pruebas/edicion-prueba.json`, que es fija y no hay que actualizar cada día.
   Son pruebas en Chrome: Safari de verdad solo lo puede comprobar el dueño en su iPhone.
3. Publica en `main` y confirma que GitHub Pages ha terminado bien.
4. Aplica el mismo cambio a la copia en Claude, sin tocar sus otros archivos ni quién puede verla. Si en esa sesión no puedes, dilo claramente: no lo des por hecho.
5. Si cambia el formato de `edition.json`, actualiza también las instrucciones de la tarea diaria. Léelas enteras primero y reenvíalas completas.
6. Di al dueño que cierre la app del todo y la vuelva a abrir. Puede tardar unos 10 minutos.
7. Si ha cambiado algo importante, actualiza este archivo.

## Pendiente

- **La tarea no subió la edición a la web el 28 de diciembre**, su primera vez automática. La escribió bien y la guardó en la copia de Claude a las 6:29, pero no llegó aquí; se subió a mano a las 9:31. Causa sin confirmar: hay que leer el registro de esa ejecución. Si se repite, la edición buena está en `ed/today`: basta con copiarla a `edition.json` y publicarla.
- Comprobar que las piezas de Historia automáticas varían de época y tema y no fuerzan la conexión. Si la tarea gasta demasiado, bajar de 3 a 2.
- Medir cuánto gasta la tarea.
- Compartirla con amigos y decidir qué países añadir.
- Más adelante: compartir en LinkedIn. Conectar carteras reales es solo una idea lejana.
