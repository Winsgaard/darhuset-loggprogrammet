# Loggprogrammet

Ett litet Windows-program som Joakim kör under raiden. Det läser spelets stridslogg
(`WoWCombatLog*.txt` i `World of Warcraft\_retail_\Logs`) och ska säga till Dårhuset hub
(darhuset.app, repot `Winsgaard/darhuset-hub`) var en pull slutar, så att sajten hämtar den från
Warcraft Logs utan att fråga om och om igen. Python med tkinter, byggt till en enda
`Loggprogrammet.exe` av GitHub.

## Arbetssätt

Samma som i darhuset-hub, läs dess `CLAUDE.md` för helheten. Det viktigaste här:

* **Joakim kodar inte.** Förklara på svenska i vardagliga ord.
* **Ändringar går på en egen gren och in via PR till `main`.** En merge bygger om .exe-filen och
  lägger den under releasen `senaste`.
* **Alla tester gröna innan PR**: `python -m pytest -q`. Samma sak körs på GitHub.
* **Inga hemligheter i repot.** Nyckeln mot sajten sparas på Joakims dator, aldrig här.
* **En fil per sak, tak 400 rader.** Fönstret, valet, följaren och tolkningen var för sig.
* **Inget frågande över nätet med jämna mellanrum.** Programmet läser den lokala filen en gång i
  sekunden — Windows säger inte pålitligt till när en fil som spelet håller öppen växer — men
  pratar med sajten bara när något hänt.

## Hur det fungerar

* **Följaren** (`foljaren.py`) börjar i slutet av den nyaste loggen, så att en kväll som pågått
  inte läses om, och går över till en nyare fil från början när spelet börjar en.
* **Tolkningen** (`loggrader.py`) läser bara `ENCOUNTER_START`, `ENCOUNTER_END` och `UNIT_DIED`.
  Tidsstämpeln är datorns egen klocka; året saknas i äldre loggar och en tidszon står i nyare.
  **Formatet är skrivet efter hur loggen ska se ut, inte prövat mot en riktig logg** — första
  raidkvällen är provet.
* **Pullen** (`pullar.py`) är från bossens början till dess slut, med spelarnas dödsfall. Ett slut
  utan sin början (programmet startade mitt i pullen) blir ingen pull.
* **Valet** (`valet.py`): vid en wipe öppnas ett fönster överst i nedre högra hörnet med
  dödsfallen i ordning. Raidledaren klickar på det där pullen var förlorad, och det som händer
  efter räknas inte. Inget val på två minuter, eller ett stängt fönster, betyder att sajtens egen
  uträkning av wipen gäller. Vid en kill öppnas inget.
* Loggmappen hittas bland de vanliga platserna eller väljs med knappen, och sparas i
  `%APPDATA%\Darhuset\loggprogrammet.json`.
* **Uppdateringen** (`uppdateringen.py`): knappen Update läser `version.txt` i releasen `senaste`
  (versionen och .exe-filens SHA-256) och jämför med `version.py`, som bygget skriver över med
  commitens korta id. Finns en nyare frågar programmet, hämtar, kollar summan, döper om sig själv
  till `.gammal`, lägger den nya på sin plats och startar den. Inget kollas utan ett klick. **Repot
  måste vara publikt**, annars lämnar GitHub inte ut filerna till programmet. Körs programmet från
  källkoden uppdaterar det inget.

## Kvar

1. **Sajten tar emot pullen.** En nyckel som admin skapar i adminpanelen och klistrar in i
   programmet; programmet skickar boss, svårighetsgrad, start, slut och valt dödsfall. Sajten letar
   själv upp guildets senaste logg och pullen med samma boss och en starttid inom någon minut — det
   ska fungera fast någon annan laddar upp loggen.
2. **Sajten hämtar en minut efter pullens slut**, en gång. Saknas pullen tas den med nästa gång
   programmet hör av sig.
3. **Lyssnaren i darhuset-hub tas bort**, med sitt frågande var 15:e sekund.
