## Allgemeine Grundsätze

- Gewöhnliche Beispiele, Grenzwerte, Spezialfälle und ungültige Eingaben jeweils
  getrennt betrachten.
- Für Funktionen mit Messungslisten zusätzlich prüfen, dass die Eingabeliste
  nach dem Aufruf unverändert ist.
- Wenn eine Funktion eine neue Liste liefert, muss diese nicht dieselbe
  Listeninstanz wie die Eingabe sein.
- Bei Eingaben mit mehr als einem möglichen Ergebnis die Reihenfolge
  berücksichtigen.

## `parse_time(time_text)`

### Gewöhnliche Beispiele

- `"14:21"` ergibt `861`.
- `"00:00"` ergibt `0`.
- `"23:59"` ergibt `1439`.
- Führende Nullen sind optional:
  - `"9:05"` und `"09:05"` ergeben beide `545`.
  - `"9:5"` ergibt `545`.

### Grenzwerte

- Kleinster gültiger Wert: `"0:0"` ergibt `0`.
- Größter gültiger Wert: `"23:59"` ergibt `1439`.
- Stunden- und Minutenwerte direkt an den Grenzen: `"0:59"` und `"23:0"`.

### Spezialfälle

- Genau ein Doppelpunkt ist erforderlich.
- Zwei numerische Bestandteile sind erforderlich; eine Stunde oder Minute darf
  nicht leer sein.
- Die Werte werden numerisch interpretiert, daher sind führende Nullen
  zulässig.

### Ungültige Eingaben

- Format ohne Doppelpunkt: `"1430"`.
- Mehr als ein Doppelpunkt: `"12:30:00"`.
- Leere Bestandteile: `":30"`, `"12:"`, `":"`.
- Nicht-numerische Bestandteile: `"ab:30"`, `"12:xx"`.
- Stunden außerhalb des Bereichs: `"24:00"` und `"-1:00"`.
- Minuten außerhalb des Bereichs: `"12:60"` und `"12:-1"`.
- Leerzeichen gehören nicht zu den numerischen Bestandteilen:
  `" 12:30"`, `"12:30 "` oder `"12 :30"`.

## `parse_measurement(line)`

### Gewöhnliche Beispiele

- `"Köln;14:21;21.7"` ergibt `("Köln", 861, 21.7)`.
- Führende und nachfolgende Leerzeichen aller drei Felder werden entfernt:
  `" Köln ; 14:21 ; 21.7 "` ergibt `("Köln", 861, 21.7)`.
- Ein Stadtname mit inneren Leerzeichen bleibt erhalten, beispielsweise
  `"Bad Homburg;09:05;10.0"`.

### Grenzwerte und Spezialfälle

- Genau drei durch `;` getrennte Felder sind erforderlich.
- Die Temperatur wird mit `float(...)` interpretiert, also sind auch
  wissenschaftliche Schreibweisen wie `"1e2"` zulässig.
- Keine meteorologische Plausibilitätsprüfung:
  - negative oder sehr große Temperaturen werden akzeptiert;
  - nicht-endliche Fließkommazahlen wie `"nan"` oder `"inf"` werden ebenfalls
    akzeptiert, sofern `float(...)` sie interpretiert.
- Unicode im Stadtnamen, etwa `"Köln"`, wird unverändert übernommen.

### Ungültige Eingaben

- Nicht-String-Eingaben: `None`, eine Zahl oder eine Liste lösen `ValueError`
  aus.
- Zu wenige oder zu viele Felder: `"Köln;14:21"` und
  `"Köln;14:21;21.7;extra"`.
- Leerer Stadtname: `";14:21;21.7"`.
- Stadtname besteht nach dem Entfernen von Leerzeichen nur aus Whitespace:
  `"   ;14:21;21.7"`.
- Ungültige Uhrzeit, beispielsweise `"Köln;24:00;21.7"`.
- Nicht interpretierbare Temperatur: `"Köln;14:21;warm"` oder
  `"Köln;14:21;"`.
- Eine leere Zeile ist ungültig.

## `filter_by_temperature(measurements, lower, upper)`

### Gewöhnliche Beispiele

- Eine Liste mit mehreren Städten und Temperaturen liefert nur die Messungen
  innerhalb des gewünschten Bereichs.
- Die Reihenfolge der passenden Messungen bleibt erhalten.

### Grenzwerte

- Untere und obere Grenze sind inklusive:
  - eine Messung mit genau `lower` wird aufgenommen;
  - eine Messung mit genau `upper` wird aufgenommen.
- `lower == upper` liefert genau die Messungen mit dieser Temperatur.
- Eine leere Messungsliste liefert eine leere Liste.
- Keine passenden Messungen liefern eine leere Liste.

### Spezialfälle

- Doppelte bzw. identische Messungen bleiben mehrfach vorhanden.
- Die Reihenfolge wird nicht geändert, auch wenn die Eingabe nicht sortiert ist.
- Das Ergebnis ist eine neue Liste, auch wenn alle Messungen passen.

### Ungültige Eingaben

- `lower > upper` löst `ValueError` aus.

### Seiteneffekte

- Die Eingabeliste bleibt unverändert.
- Die neue Ergebnisliste kann unabhängig verändert werden, ohne die Eingabe zu
  verändern.

## `average_temperature(measurements, city)`

### Gewöhnliche Beispiele

- Der Mittelwert aller Messungen einer Stadt wird berechnet.
- Messungen anderer Städte werden nicht berücksichtigt.
- Eine einzelne passende Messung ergibt diese Temperatur als Mittelwert.

### Grenzwerte und Spezialfälle

- Mehrere passende Messungen werden vollständig berücksichtigt, einschließlich
  gleicher Messungen.
- Ein Stadtname wird case-sensitive verglichen:
  `"Köln"` und `"köln"` sind unterschiedliche Städte.
- Ein anderer Schreibweisenfall wird nicht als Treffer betrachtet.

### Ungültige Eingaben

- Keine Messung für die angefragte Stadt löst `ValueError` aus.
- Eine leere Messungsliste löst `ValueError` aus.

### Seiteneffekte

- Die Eingabeliste bleibt unverändert.

## `hottest_measurement(measurements)`

### Gewöhnliche Beispiele

- Bei einer eindeutigen höchsten Temperatur wird diese Messung zurückgegeben.

### Grenzwerte und Spezialfälle

- Bei gleicher höchster Temperatur wird die Messung mit der frühesten Uhrzeit
  gewählt, unabhängig davon, welche dieser Messungen in der Eingabe zuerst
  vorkommt.
- Haben mehrere Messungen sowohl dieselbe höchste Temperatur als auch dieselbe
  Uhrzeit, bleibt die zuerst vorkommende Messung maßgeblich.
- Eine nicht-leere Sequenz kann auch als Tupel übergeben werden.

### Ungültige Eingaben

- Eine leere Sequenz löst `ValueError` aus.

### Seiteneffekte

- Die Eingabeliste bleibt unverändert.