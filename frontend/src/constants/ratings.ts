// Lucas Backend rechnet mit SM-2: 0 = gar nicht gewusst … 5 = perfekt.
// Die 4 Buttons aus Figma werden auf SM-2-Noten abgebildet (mit Luca abstimmen):
export const RATINGS = [
  { value: 1, label: 'Nochmal', key: '1' }, // falsch → Karte kommt bald wieder
  { value: 3, label: 'Schwer', key: '2' },  // richtig, aber mit Mühe
  { value: 4, label: 'Gut', key: '3' },
  { value: 5, label: 'Leicht', key: '4' },
] as const
