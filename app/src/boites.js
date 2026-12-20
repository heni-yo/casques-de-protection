function limiter(valeur, maximum) {
  if (valeur < 0) return 0;
  if (valeur > maximum) return maximum;
  return valeur;
}

// Un clic au milieu d'une photo de 500 pixels de large donne x = 250.
export function versImage(evenement, rectangle, largeur, hauteur) {
  const x = evenement.clientX - rectangle.left;
  const y = evenement.clientY - rectangle.top;
  return {
    x: limiter((x / rectangle.width) * largeur, largeur),
    y: limiter((y / rectangle.height) * hauteur, hauteur),
  };
}

// On accepte les deux sens de dessin, quel que soit le premier coin.
export function boiteDepuisDeuxPoints(a, b) {
  const gauche = Math.min(a.x, b.x);
  const haut = Math.min(a.y, b.y);
  const droite = Math.max(a.x, b.x);
  const bas = Math.max(a.y, b.y);
  return [gauche, haut, droite, bas];
}
