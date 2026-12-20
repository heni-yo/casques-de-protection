import { COULEURS } from '../api';
import { versImage } from '../boites';
import ImageProtegee from './ImageProtegee';

// Le même dessin sert à consulter les résultats et à corriger les boîtes.
export default function PhotoBoites({ image, boites, premierCoin, onPoint }) {
  const { largeur, hauteur } = image;
  const trait = largeur / 250;

  function cliquer(evenement) {
    if (!onPoint) return;
    const cadre = evenement.currentTarget.getBoundingClientRect();
    onPoint(versImage(evenement, cadre, largeur, hauteur));
  }

  return (
    <div className="photo">
      <ImageProtegee chemin={'/images/' + image.id + '/fichier'} alt={'Photo ' + image.id} />
      {largeur && (
        <svg
          viewBox={`0 0 ${largeur} ${hauteur}`}
          onClick={cliquer}
          style={{ cursor: onPoint ? 'crosshair' : 'default' }}
        >
          {boites.map((detection, index) => {
            const [x1, y1, x2, y2] = detection.boite;
            const couleur = COULEURS[detection.classe];
            return (
              <g key={index}>
                <rect x={x1} y={y1} width={x2 - x1} height={y2 - y1} stroke={couleur} strokeWidth={trait} fill="none" />
                <text
                  x={x1}
                  y={Math.max(trait * 9, y1 - trait)}
                  fontSize={trait * 9}
                  fill={couleur}
                  stroke="black"
                  strokeWidth={trait / 3}
                  paintOrder="stroke"
                >
                  {index + 1}
                </text>
              </g>
            );
          })}
          {premierCoin && <circle cx={premierCoin.x} cy={premierCoin.y} r={trait * 3} fill="white" stroke="black" />}
        </svg>
      )}
    </div>
  );
}
