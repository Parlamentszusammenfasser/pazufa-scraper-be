# Fragen und Bitten an das Abgeordnetenhaus

Was uns an der [PARDOK-API](https://pardok.parlament-berlin.de/portala/opendata.tt.html) (Version "BETA") und ihren Daten auffällt. Die Liste ist
die Grundlage für Nachfragen beim Abgeordnetenhaus. Sie ist deshalb auf Deutsch.

**So wird sie gepflegt:** Neue Punkte bekommen die nächste freie Nummer, ein nachprüfbares Beispiel und das Datum der letzten Prüfung. Nummern werden
nicht neu vergeben. Fehler, die wir bis zur Behebung selbst korrigieren, stehen mit ihrer Nummer in
`pazufa_scraper_be/corrections/`. Status: `offen`, `gemeldet` (mit Datum) oder `erledigt` (mit Datum und Antwort).

## Bitten zur API

| Nr. | Bitte | Warum | Beispiel | Geprüft | Status |
| -- | -- | -- | -- | -- | -- |
| A1 | Den **Beratungsstand** in die Antworten aufnehmen. | Er lässt sich nur als Filter `f.beratungsstand` abfragen. Um das Ergebnis einer Lesung zu erfahren, müssen wir für jeden Wert eine eigene Abfrage stellen. Neue Werte bemerken wir nicht. | `/plenarprotokoll?f.wahlperiode=19&f.beratungsstand=Angenommen` | 2026-12-23 | offen |
| A2 | Die **möglichen Werte** für Vorgangstyp, Dokumenttyp und Beratungsstand dokumentieren, z. B. als `enum` in der OpenAPI-Spezifikation. | Ein unbekannter Wert liefert 0 Treffer statt eines Fehlers. Eine Umbenennung sieht für uns so aus, als gäbe es keine Gesetze mehr. Unbekannte Parameter werden dagegen mit Status 400 abgelehnt. | `/vorgang?f.wahlperiode=20&f.vorgangstyp=GibtEsNicht` | 2026-12-23 | offen |
| A3 | `aktualisiert` am **Vorgang** auch dann ändern, wenn ein Dokument dazukommt oder sich ändert. | Mit `f.aktualisiert.start` lassen sich Änderungen sonst nicht zuverlässig finden. Bei 277 von 318 Gesetzen der WP 19 ist ein Dokument neuer als der Vorgang. | V-458076: Vorgang vom 03.09.2026, Gesetzblatt D-459782 vom 07.10.2026 | 2026-12-23 | offen |
| A4 | Die **Sachgebiete** aufnehmen. | Im XML-Export sind sie enthalten, in der API fehlen sie. | alle Vorgänge | 2026-12-23 | offen |
| A5 | Einen Endpunkt für das **Gesetz- und Verordnungsblatt** anbieten. | Es gibt Endpunkte für Drucksachen, Plenar- und Ausschussprotokolle, aber keinen für das Gesetzblatt. Es ist nur über den Vorgang zu finden. | | 2026-12-23 | offen |

## Fragen

| Nr. | Frage | Beispiel | Geprüft | Status |
| -- | -- | -- | -- | -- |
| F1 | Woran erkennt man zuverlässig ein **Gesetz**? Der Vorgangstyp reicht nicht: Das Gesetz zum "Volksentscheid Baum" ist eine `Unterrichtung`, hatte aber zwei Lesungen und steht im Gesetzblatt. | V-435044 | 2026-12-23 | offen |
| F2 | Warum sind an einer Lesung **Beschlussprotokolle zu anderen Themen** verlinkt? | D-438589 (V-435044): Die I. Lesung zu Drucksache 19/2573 verweist auf `p19-071bs1008-wahl.pdf` und `p19-071bs0977-wahl.pdf`. | 2026-12-23 | offen |
| F3 | Warum ist bei vielen Beschlussempfehlungen eines Fachausschusses nur der **Hauptausschuss als Urheber** eingetragen? Das betrifft 44 Beschlussempfehlungen zu Gesetzen der WP 19. | D-458501 (Drs 19/3500): Laut Erläuterung vom Ausschuss für Kultur, Engagement und Demokratieförderung. | 2026-12-23 | offen |
| F4 | Lässt sich erkennen, dass ein Punkt in einer Sitzung nur **von der Tagesordnung abgesetzt** wurde? Er sieht aus wie eine normale Ausschussberatung. | D-452616 (V-435029): Beratung am 15.04.2026, obwohl das Plenum den Antrag am 26.03.2026 abgelehnt hatte. Laut Protokoll wurde er abgesetzt. | 2026-12-23 | offen |
| F5 | Lässt sich der **Beratungsstand bis zur WP 15** ergänzen? Das Ergebnis steht dort nur in der Erläuterung, z. B. "Annahme" oder "Abgelehnt". Der Filter `f.beratungsstand` liefert 0 Treffer. | `/plenarprotokoll?f.wahlperiode=15&f.beratungsstand=Angenommen`, D-155918 (V-1937) | 2026-12-23 | offen |
| F6 | Sind die **Gesetzblätter der WP 11 bis 14** digital verfügbar? An den Vorgängen ist keins verlinkt. In der WP 15 und 16 fehlt etwa die Hälfte. | E-679 (WP 14) | 2026-12-30 | offen |

## Fehler in den Daten

Geprüft wurden vor allem die Gesetze der WP 19. Die Stellen in den Dokumenten haben wir nachgesehen.

| Nr. | Fehler | Wo | Geprüft | Status |
| -- | -- | -- | -- | -- |
| D1 | **Falsches PDF:** Zum Plenarprotokoll 19/40 ist `p19-014-wp.pdf` verlinkt statt `p19-040-wp.pdf`. | D-383540 (V-377997) | 2026-12-23 | offen |
| D2 | **Beratungsstand fehlt:** Bei der II. Lesung fehlt "Angenommen". Laut Plenarprotokoll 19/50 wurde die Vorlage angenommen, das Gesetz ist veröffentlicht. | D-391403 (V-384190) | 2026-12-23 | offen |
| D3 | **Falsches Datum:** 18.11.2023, laut Protokoll war die Sitzung am 18.10.2023. | D-381651 (V-377997) | 2026-12-23 | offen |
| D4 | **Falsches Datum:** Drucksache 19/3423 hat den 29.07.2026, in der Drucksache steht der 29.06.2026. | D-455514 (V-386470) | 2026-12-23 | offen |
| D5 | **Falsches Datum:** Das Gesetz im Gesetzblatt 5/2026 hat den 16.03.2026, im Gesetzblatt steht der 16.02.2026. | D-445477 (V-442091) | 2026-12-23 | offen |
| D6 | **Tippfehler im Namen des Ausschusses** (Feld `erlaeuterung`): "für für Umwelt und Klimaschutz", "Ausschuss für Ausschuss für Stadtentwicklung, Bauen und Wohnen" und "Umwelt und Klimaschutz" statt "Umwelt- und Klimaschutz". | D-421692 (V-378230), D-421640 (V-417361), D-382585 (V-368137) | 2026-12-23 | offen |
| D7 | **Protokolle nicht verlinkt:** Das PDF ist unter der üblichen Adresse abrufbar, fehlt aber in der API, oder es ist nur die Version `-vorab` verlinkt. Wir haben 17 Fälle gefunden, siehe unten. | siehe unten | 2026-12-29 | offen |
| D8 | **Vorgang doppelt:** Die API liefert zwei Vorgänge der WP 15 und 16 zweimal mit derselben Id. V-5928 unterscheidet sich dabei nur im Feld `datum`. | V-5928, V-177857 | 2026-12-23 | offen |
| D9 | **Links mit falschem Pfad:** Teile des Pfads sind doppelt oder mit Backslashes geschrieben. Unter der üblichen Adresse sind die PDFs abrufbar. Das betrifft 13 Dokumente der WP 18, eins der WP 13 und zwei der WP 11. | D-344914 (V-344911), D-71243 (C-180), D-830 (A-619) | 2026-12-23 | offen |
| D10 | **Dokumentart klein geschrieben:** `g` statt `G`. | D-155919 (V-1937) | 2026-12-23 | offen |
| D11 | **Falsches Datum in älteren Wahlperioden:** Zwei Sitzungen haben das falsche Jahr: 20.06.2017 statt 20.06.2018 und 06.04.2014 statt 06.04.2016. Der Antrag 18/0026 ist auf den 26.11.2016 datiert, die I. Lesung war aber schon am 24.11.2016. Die 17. Plenarsitzung der WP 16 war am 13.09.2007 (nicht 17.09.), die 34. Sitzung des Kulturausschusses der WP 15 am 08.12.2003 (nicht 10.12.). | D-295624 (V-295179), D-269246 (V-268840), D-274944 (V-274943), D-185529 (V-185527), D-153359 (V-1406) | 2026-12-23 | offen |
| D12 | **Gesetzentwurf doppelt:** Die Drucksache 16/2600 ist zweimal als Gesetzentwurf eingetragen, einmal davon als Band 1 des Haushaltsplans. | D-223716 (V-204889) | 2026-12-23 | offen |
| D13 | **Links auf Gesetzblätter mit falschem Dateinamen:** Drei Links der WP 15 führen zu einem 404, weil die Datei mit Bindestrich statt Unterstrich heißt, z. B. `g05420734-1.pdf` statt `g05420734_1.pdf`. | D-169150 (V-165762), D-169151 (V-2276), D-155774 (V-1907) | 2026-12-30 | offen |
| D14 | **Falsches PDF in älteren Wahlperioden:** Verlinkt ist das Protokoll einer anderen Sitzung oder eines anderen Ausschusses, einmal auch ein anderes Gesetz. Richtig wären `bjf18-045-ip.pdf`, `uph17-012-bp.pdf` und zweimal `r16-015-bp.pdf` und `r16-015-wp.pdf` (dort ist auch die Nummer der Sitzung falsch: 12 statt 15). Zur Bekanntmachung im Gesetzblatt 22/2005 haben wir kein PDF gefunden. | D-315545 (V-312469), D-241379 (V-240254), D-184441 (V-184149), D-181739 (V-181508), D-152535 (V-1229) | 2026-12-23 | offen |
| D15 | **Ausschuss als Plenum eingetragen:** Die 9. Sitzung des Hauptausschusses am 28.03.2012 steht als Plenarprotokoll 17/9 in den Daten und verlinkt auch dieses. | D-227439 (V-225450) | 2026-12-23 | offen |
| D16 | **Sitzung doppelt:** Die 6. Sitzung des Hauptausschusses vom 07.03.2012 ist ein zweites Mal mit dem 23.03.2012 eingetragen. | D-226943 (V-225450) | 2026-12-23 | offen |
| D17 | **Links auf Ausschussprotokolle mit falschem Dateinamen:** In den WP 11 bis 13 führen fast 400 Links zu einem 404, weil die Datei anders heißt: `ha13-066-bp.pdf` statt `ha13066.b.pdf`, `ha12-002-ip.pdf` statt `ha12-002-ip-auszug.pdf`, `innsicho11-033-ip.pdf` statt `ainnsicho11-033-ip.pdf`, `iso13-067-ip.pdf` statt `inn13067.i.pdf`, `uad12-012-bp.pdf` statt `d12-012-bp-auszug.pdf`. Unter dem üblichen Namen sind die meisten abrufbar. In der WP 14 stimmen die kurzen Namen dagegen. | `ha13066.b.pdf` (C-1394) | 2026-12-23 | offen |
| D18 | **Defekte Datei:** Die Drucksache 13/910 (`d0910.pdf`) ist kein lesbares PDF, sie besteht größtenteils aus Nullbytes. | C-613 | 2026-12-23 | offen |
| D19 | **Abgekürzte Ausschussnamen:** In den WP 11 bis 14 steht bei einigen Ausschüssen nur ein Kürzel statt des Namens, z. B. `AVerf`, `AWiBetr` oder `UA Theater (AHaupt)`. | D-44747 (B-1157), D-74544 (C-1741) | 2026-12-23 | offen |
| D20 | **Falscher Dokumenttyp:** Zwei zweite Lesungen sind als "Behandlung im Plenum" eingetragen. Die Plenarprotokolle 18/84 (16.09.2021) und 15/65 (17.03.2005) nennen sie "Zweite Lesung" und "Dringliche II. Lesung". | D-349276 (V-333187), D-156227 (V-2008) | 2026-12-23 | offen |
| D21 | **Plenarprotokolle nicht verlinkt:** In den WP 11 bis 14 ist bis auf zwei Lesungen der WP 11 kein Plenarprotokoll verlinkt. Alle 209 Sitzungen, in denen Gesetze beraten wurden, sind aber unter der üblichen Adresse abrufbar. | `p11-037.pdf` (A-638), `p12083.pdf` (B-3116), `p13040.pdf` (C-1320), `p14020.pdf` (E-459) | 2026-12-30 | offen |
| D22 | **I. und II. Lesung nur als II. Lesung eingetragen:** Laut Plenarprotokoll 12/8 (23.05.1991) wurde die Drucksache 12/303 in einer verbundenen I. und II. Lesung beraten. | D-48173 (B-263) | 2026-12-30 | offen |

### Nicht verlinkte Protokolle (D7)

| Dokument | Vorhandenes PDF |
| -- | -- |
| D-454853 (V-454806) | `bem19-076-ip.pdf` |
| D-454129 (V-447742) | `dd19-075-ip.pdf` |
| D-445449 (V-444645) | `dd19-072-ip.pdf` |
| D-435780 (V-435029) | `iso19-068-bp.pdf` |
| D-445243 (V-445139) | `sp19-062-ip.pdf`, `sp19-062-wp.pdf` |
| D-445242 (V-445139) | `dd19-069-ip.pdf` |
| D-442265 (V-437392) | `h19-095-ip.pdf` |
| D-441519 (V-437392) | `h19-092-ip.pdf` |
| D-440670 (V-437392) | `h19-088-ip.pdf`, `h19-088-wp.pdf` |
| D-439693 (V-437392) | `h19-085-ip.pdf`, `h19-085-wp.pdf` |
| D-438948 (V-437392) | `h19-083-ip.pdf` |
| D-437466 (V-437392) | `m19-058-ip.pdf` |
| D-437463 (V-437392) | `vfs19-035-ip.pdf` |
| D-439695 (V-435044) | `h19-087-ip.pdf`, `h19-087-wp.pdf` |
| D-422418 (V-421459) | `h19-070-ip.pdf` |
| D-421468 (V-421459) | `h19-068-ip.pdf` |
| D-378004 (V-377997) | `vfs19-015-ip.pdf` |
