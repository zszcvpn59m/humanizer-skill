## 3 Ergebnisse der Pilotphase

Die Pilotphase hat eindrücklich gezeigt, dass das neue Buchungssystem einen entscheidenden Beitrag zur Entlastung der Disposition leistet. Zwischen dem 1. März und dem 31. Mai 2026 wurden 4'812 Fahrten über das System disponiert, was einem Anteil von 63,4 % aller Fahrten entspricht. Die durchschnittliche Dispositionszeit pro Fahrt sank dabei von 4,2 auf 2,9 Minuten (Meier & Brunner, 2025, S. 14). Es ist wichtig zu beachten, dass diese Werte nicht nur die Effizienz, sondern auch die Zufriedenheit der Mitarbeitenden widerspiegeln.

| Kennzahl | Vor Pilot | Pilot | Veränderung |
|---|---|---|---|
| Dispositionszeit pro Fahrt (Min.) | 4,2 | 2,9 | −31 % |
| Fehlbuchungen pro 1'000 Fahrten | 18 | 7 | −61 % |
| Kosten pro Fahrt (CHF) | 12.40 | 11.85 | −4,4 % |

Die Leiterin der Disposition fasste es so zusammen: «Wir telefonieren halb so viel wie vorher, aber die schwierigen Fälle landen immer noch bei uns.» Dieses Zitat unterstreicht, dass das System zwar die Routine übernimmt, die Ausnahmen jedoch weiterhin menschliche Erfahrung erfordern.

Die Schnittstelle zum Abrechnungssystem wurde wie folgt konfiguriert:

```yaml
export:
  interval: 15m
  target: sap-fi
  retry: 3
```

Gemäss dem Zwischenbericht des Kantons [1] dürfte die Einführung in den übrigen drei Regionen bis Ende 2027 abgeschlossen sein, sofern die Finanzierung von CHF 1,2 Mio. vom Regierungsrat bewilligt wird. Eine erste Auswertung der Nutzerbefragung (n = 87, Rücklauf 71 %) deutet darauf hin, dass ältere Fahrgäste die telefonische Buchung möglicherweise weiterhin bevorzugen. Zusammenfassend lässt sich sagen, dass die Pilotphase die Erwartungen klar übertroffen hat und eine solide Grundlage für den weiteren Ausbau bildet.

[1] Kanton Thurgau, Amt für öffentlichen Verkehr: Zwischenbericht Rufbus 2026, https://example.org/tg/rufbus-zwischenbericht-2026.pdf
