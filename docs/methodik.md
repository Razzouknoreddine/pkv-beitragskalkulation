# Methodik

Dieses Dokument beschreibt das Rechenmodell von `pkv_kalkulation` und verweist auf die
Rechtsgrundlagen. Notation nach Milbrodt/Röhrs.

## 1. Rechnungsgrundlagen (§ 2 KVAV)

| Symbol | Bedeutung | Im Code |
|---|---|---|
| $q_x$ | einjährige Sterbewahrscheinlichkeit | `rg.q` |
| $w_x$ | einjährige Stornowahrscheinlichkeit | `rg.w` |
| $k_x$ | normiertes Kopfschadenprofil | `rg.k` |
| $G$ | Grundkopfschaden in Euro | `rg.grundkopfschaden` |
| $K_x = G\,k_x$ | Kopfschaden eines $x$-Jährigen | `rg.kopfschaeden` |
| $r$, $v=1/(1+r)$ | Rechnungszins (≤ 3,5 %, § 4 KVAV), Abzinsungsfaktor | `rg.rechnungszins`, `rg.v` |
| $\omega$ | kalkulatorisches Höchstalter | `rg.omega` |

Kopfschäden sind nach § 6 KVAV die im Beobachtungszeitraum auf einen Versicherten entfallenden
durchschnittlichen Leistungen, je Tarif und Alter. Das Profil $k_x$ wird auf ein Normierungsalter
$x_0$ bezogen: $k_{x_0}=1$, also $K_{x_0}=G$.

## 2. Ausscheideordnung und Kommutationswerte

Tod und Storno werden als unabhängige Ausscheideursachen am Jahresende modelliert:

$$
l_{x+1} = l_x\,(1-q_x)(1-w_x), \qquad l_{x_{\min}} = 100\,000 .
$$

$$
D_x = l_x\, v^{x}, \qquad N_x = \sum_{y=x}^{\omega} D_y, \qquad
NK_x = \sum_{y=x}^{\omega} D_y K_y .
$$

Daraus folgen der Rentenbarwert (Beitragsbarwert je 1 € p. a., vorschüssig) und der Leistungsbarwert:

$$
\ddot a_x = \frac{N_x}{D_x}, \qquad A_x = \frac{NK_x}{D_x}.
$$

Leistungen werden wie im Referenzbeispiel zu Jahresbeginn bewertet, also ohne Halbjahresverschiebung.

## 3. Nettoprämie: Äquivalenzprinzip

Für einen Neuzugang mit Eintrittsalter $x$ gilt Beitragsbarwert = Leistungsbarwert:

$$
P_x\,\ddot a_x = A_x
\quad\Longrightarrow\quad
P_x = \frac{NK_x}{N_x} = G\cdot p_x, \qquad p_x = \frac{\sum_{y\ge x} D_y k_y}{\sum_{y\ge x} D_y}.
$$

$p_x$ heißt *normierte Nettoprämie*. Die Prämie ist linear in $G$. Deshalb wirkt eine reine
Leistungssteigerung proportional auf die Prämie.

### Referenzbeispiel (drei Jahre)

Kopfschäden 250 €, 700 €, 1.200 €; 10 % Ausscheiden p. a.; $r=2{,}5\,\%$:

| Jahr | Überlebende | Diskont | Leistung | Barwert Leistung | Barwert Beitrag |
|---|---|---|---|---|---|
| 1 | 1,00 | 1,0000 | 250 € | 250,00 € | 1,0000 P |
| 2 | 0,90 | 0,9756 | 700 € | 614,63 € | 0,8780 P |
| 3 | 0,81 | 0,9518 | 1.200 € | 925,16 € | 0,7710 P |
| Σ | | | | **1.789,80 €** | **2,6490 P** |

$\Rightarrow P = 1.789{,}80 / 2{,}6490 = \mathbf{675{,}65\ €}$.

Vergleich: ohne Zins und ohne Ausscheiden 716,67 €; ohne Zins mit Ausscheiden 683,39 €; mit Zins
ohne Ausscheiden **708,85 €**. Die Vorlage nennt 708,45 €; das ist ein Druckfehler, wie
$(250 + 700v + 1200v^2)/(1+v+v^2)$ mit $v = 1/1{,}025$ zeigt.

## 4. Bruttoprämie

Vereinfachtes, gezillmertes Modell:

$$
B\,(1-\beta-\gamma) - \alpha\,\frac{B}{\ddot a_x} = P_x + \delta
\quad\Longrightarrow\quad
B = \frac{P_x + \delta}{1-\beta-\gamma-\alpha/\ddot a_x}.
$$

* $\alpha$: einmalige Abschlusskosten als Vielfaches der Jahresbruttoprämie (gezillmert),
* $\beta$: Verwaltungskosten, $\gamma$: Sicherheits- und sonstige relative Zuschläge (§ 7 KVAV),
* $\delta$: absolute Zuschläge (§ 8 KVAV).

Danach folgt optional der gesetzliche Zuschlag von 10 % nach § 149 VAG. Er ist hier vereinfacht auf
Eintrittsalter 21–60 begrenzt und fließt in der Praxis in die Alterungsrückstellung.

## 5. Alterungsrückstellung

Prospektiv, nach $t$ Jahren:

$$
V_x(t) = A_{x+t} - P_x\,\ddot a_{x+t} = \frac{NK_{x+t} - P_x N_{x+t}}{D_{x+t}}.
$$

Retrospektiv, aus den aufgezinsten Beitragsüberschüssen:

$$
V_x(t) = \frac{1}{D_{x+t}} \sum_{s=0}^{t-1} \bigl(P_x - K_{x+s}\bigr)\, D_{x+s}.
$$

Beide Darstellungen sind unter dem Äquivalenzprinzip identisch, und $V_x(0)=0$. Das testet
`tests/test_alterungsrueckstellung.py`.

**Fallende Profile.** Sinkt $k_x$ ab einem Alter (z. B. Zahntarife), kann $V_x(t)<0$ werden. Das
Modell erkennt das mit `hat_negative_rueckstellung`. In der Praxis ist dann ein besonderes
Kalkulationsverfahren nötig.

## 6. Beitragsanpassung (§ 203 VVG, § 155 VAG, §§ 15–16 KVAV)

1. **Extrapolation.** Die beobachteten Grundkopfschäden $G_{t-2}, G_{t-1}, G_t$ werden per linearer
   Regression auf einen Zeitpunkt 18 Monate nach Ende des letzten Beobachtungszeitraums
   extrapoliert. Liegen die Beobachtungen in der Jahresmitte, sind das 2 Jahre nach $t$:
   $\bar G = \hat a + \hat b\,(t+2)$.
2. **Auslösender Faktor.** $AF = \bar G / G^{\text{rm}}$.
3. **Schwellenwert.** Bei $|AF-1| > 10\,\%$ (Leistungen, tariflich ggf. niedriger) bzw. $> 5\,\%$
   (Sterbewahrscheinlichkeiten) werden alle Rechnungsgrundlagen überprüft. Ist die Abweichung
   nicht nur vorübergehend, wird mit Zustimmung des Treuhänders angepasst.
4. **Neue Prämie im Bestand.** Für einen Versicherten im erreichten Alter $y$ mit vorhandener
   Rückstellung $V^{\text{alt}}$ gilt:

$$
P^{\text{neu}} = \frac{A^{\text{neu}}_y - V^{\text{alt}}}{\ddot a^{\text{neu}}_y}.
$$

Beispiel: $G = 9{,}20;\ 9{,}60;\ 10{,}00 \Rightarrow \bar G = 10{,}80$.
Mit $G^{\text{rm}} = 9{,}00$ ist $AF = 1{,}20$, also wird angepasst. Mit $G^{\text{rm}} = 10{,}00$ ist
$AF = 1{,}08$, also keine Anpassung.

## 7. Versicherungstechnisches Risiko

| Risiko | Ursache | Gegenmittel |
|---|---|---|
| Irrtumsrisiko | falsche Schätzung der wahren Schadengesetzmäßigkeit | vorsichtige Rechnungsgrundlagen, Sicherheitszuschlag |
| Änderungsrisiko | künftige Entwicklung (Medizin, Lebenserwartung) | Beitragsanpassung |
| Zufallsrisiko | zufällige Abweichungen der Realisationen | Kollektiv (Gesetz der großen Zahlen) und Zeit |
