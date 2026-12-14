## 3 Ergebnisse der Pilotphase

In der Pilotphase hat sich gezeigt, dass das neue Buchungssystem die Disposition entlastet. Zwischen dem 1. März und dem 31. Mai 2026 wurden 4'812 Fahrten über das System disponiert, das sind 63,4 % aller Fahrten. Die durchschnittliche Dispositionszeit pro Fahrt sank von 4,2 auf 2,9 Minuten (Meier & Brunner, 2025, S. 14) [Autor: Belegt eine Quelle von 2025 den Pilotwert von 2026?]. Diese Werte spiegeln neben der Effizienz auch die Zufriedenheit der Mitarbeitenden wider.

| Kennzahl | Vor Pilot | Pilot | Veränderung |
|---|---|---|---|
| Dispositionszeit pro Fahrt (Min.) | 4,2 | 2,9 | −31 % |
| Fehlbuchungen pro 1'000 Fahrten | 18 | 7 | −61 % |
| Kosten pro Fahrt (CHF) | 12.40 | 11.85 | −4,4 % |

Die Leiterin der Disposition fasste es so zusammen: «Wir telefonieren halb so viel wie vorher, aber die schwierigen Fälle landen immer noch bei uns.» [Autor: Hat sie das wörtlich so gesagt?] Das System übernimmt also die Routine, während die Ausnahmen nach wie vor menschliche Erfahrung erfordern.

Die Schnittstelle zum Abrechnungssystem wurde wie folgt konfiguriert:

```yaml
export:
  interval: 15m
  target: sap-fi
  retry: 3
```

Gemäss dem Zwischenbericht des Kantons [1] dürfte die Einführung in den übrigen drei Regionen bis Ende 2027 abgeschlossen sein, sofern der Regierungsrat die Finanzierung von CHF 1,2 Mio. bewilligt. Eine erste Auswertung der Nutzerbefragung (n = 87, Rücklauf 71 %) deutet darauf hin, dass ältere Fahrgäste weiterhin lieber telefonisch buchen. Die Pilotphase hat die Erwartungen klar übertroffen, und der weitere Ausbau kann sich auf ihre Ergebnisse stützen.

[1] Kanton Thurgau, Amt für öffentlichen Verkehr: Zwischenbericht Rufbus 2026, https://example.org/tg/rufbus-zwischenbericht-2026.pdf
