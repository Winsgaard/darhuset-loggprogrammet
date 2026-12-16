# WipeCall

WipeCall (repot och koden heter loggprogrammet) är ett litet Windows-program som Joakim kör under raiden. Det läser spelets stridslogg
(`WoWCombatLog*.txt` i `World of Warcraft\_retail_\Logs`) och ska säga till Dårhuset hub
(darhuset.app, repot `Winsgaard/darhuset-hub`) var en wipe började, och på sikt var en pull slutar,
så att sajten hämtar den från Warcraft Logs utan att fråga om och om igen. Python med tkinter, och pystray för ikonen vid klockan. GitHub bygger det till
ett installationsprogram, `WipeCall-setup.exe`.

## Arbetssätt

Samma som i darhuset-hub, läs dess `CLAUDE.md` för helheten. Det viktigaste här:

* **Joakim kodar inte.** Förklara på svenska i vardagliga ord.
* **Ändringar går på en egen gren och in via PR till `main`.** En merge bygger om setup-filen och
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
* **Pullen** (`pullar.py`) är från bossens början till dess slut, med spelarnas dödsfall och
  fasbytena. Ett slut utan sin början (programmet startade mitt i pullen) blir ingen pull.
* **Fasbytena** (`faser.py`) är fasta tider från bossens början, per boss och svårighetsgrad:
  loggen har ingen rad för ett fasbyte, och vid Ula'teks P3 står ingenting från bossen alls. Tiderna
  tas ur sajtens rådata (`/analys/{kod}/{pull}/radata?fran=&till=`) och Warcraft Logs fasbyten.
  Ula'tek Mythic: P2 2:54, I1 5:19, P3 6:14. Saknas bossen i tabellen blir det inga fasknappar.
* **Valet** (`valet.py`): vid en wipe öppnas ett fönster överst i nedre högra hörnet med
  dödsfallen och fasbytena i ordning, fasbytena i fetstil. Raidledaren klickar på det där pullen
  var förlorad, och det som händer efter räknas inte; ett fasbyte betyder att wipen började där.
  Inget val på två minuter, eller ett stängt fönster, betyder att sajtens egen
  uträkning av wipen gäller, och inget skickas. Vid en kill öppnas inget.
* **Sajten** (`sajten.py`, `sandningen.py`): valet skickas till `/loggprogrammet/wipe` med boss,
  svårighetsgrad, start och slut i datorns klocka och tidszon, och valets namn och tid in i
  pullen. Sajten hittar pullen på starttiden och sätter valet som admins Wipe here; hur står i
  darhuset-hubs `docs/lyssnaren.md`. Sajtens svar står sist på pullens rad (on site, waits for the
  log, site found no such death, eller varför det inte kom fram). Det som inte kom fram skickas
  igen nästa gång något kommer fram eller en nyckel sparas. Skicka i en egen tråd.
* **Nyckeln** skapar admin under Admin → System → WipeCall på sajten. Den klistras in med Site key, sparas i
  `loggprogrammet.json` och provas direkt mot `/loggprogrammet/key`. Utan rätt nyckel tar sajten
  inte emot något, så repot och programmet kan vara publika.
* Loggmappen hittas bland de vanliga platserna eller väljs med knappen, och sparas i
  `%APPDATA%\Darhuset\loggprogrammet.json`.
* **Ögonen** (`faltet.py`, `ogonen.ico`): Dårhusets ögon, ritade ur sajtens `favicon.svg`, är
  programmets ikon i fönstret, på .exe-filen, genvägarna och installationen. **Minimeras fönstret
  ligger programmet som ögonen vid klockan** i stället för i aktivitetsfältet; ett klick tar fram
  det, högerklick ger Show och Quit. Krysset stänger programmet som förut.
  **Vid inloggningen startar det gömt**: genvägen i Autostart har `--hidden`. Startmenyn och
  omstarten efter Update visar fönstret.
* **Installationen** (`installation.iss`, Inno Setup): bara för det egna kontot, utan
  administratör, i `%LOCALAPPDATA%\Programs\WipeCall` (den som installerade före namnbytet har kvar `Darhuset Loggprogrammet`; samma AppId gör det till samma program). Genväg i Startmenyn, och
  programmet startar när man loggar in. PyInstaller bygger en mapp, inte en enda .exe: en fil som
  packar upp sig själv vid varje start fick Windows att larma om trojan.
* **Uppdateringen** (`uppdateringen.py`): knappen Update läser `version.txt` i releasen `senaste`
  (versionen och setup-filens SHA-256) och jämför med `version.py`, som bygget skriver över med
  commitens korta id. Finns en nyare frågar programmet, hämtar setup-filen, kollar summan, läser
  in den igen (har Windows tagit bort den märks det där) och kör den tyst; installationen stänger
  programmet, byter filerna och startar det igen. Inget kollas utan ett klick. **Repot måste vara
  publikt**, annars lämnar GitHub inte ut filerna. Körs programmet från källkoden uppdaterar det
  inget.

## Kvar

1. **Sajten hämtar en minut efter pullens slut**, en gång. Programmet skickar då varje pull, också
   kills. Saknas pullen tas den med nästa gång programmet hör av sig.
2. **Lyssnaren i darhuset-hub tas bort**, med sitt frågande var 15:e sekund.
