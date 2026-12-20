import { IonButton } from '@ionic/react';
import { useState } from 'react';

import { NOMS_CLASSES } from '../api';
import { boiteDepuisDeuxPoints } from '../boites';
import PhotoBoites from './PhotoBoites';

export default function Editeur({ image, boitesDepart, onEnregistrer, onAnnuler, occupe }) {
  const [boites, setBoites] = useState(boitesDepart);
  const [premierCoin, setPremierCoin] = useState(null);
  const [classe, setClasse] = useState('sans_casque');

  // Le premier clic choisit un coin. Le second termine le rectangle.
  function dessiner(point) {
    if (!premierCoin) {
      setPremierCoin(point);
      return;
    }
    const boite = boiteDepuisDeuxPoints(premierCoin, point);
    const [x1, y1, x2, y2] = boite;
    if (x2 > x1 && y2 > y1) {
      setBoites([...boites, { classe, boite }]);
    }
    setPremierCoin(null);
  }

  function changerClasse(index) {
    const copie = [...boites];
    const ancienne = copie[index];
    const nouvelle = ancienne.classe === 'sans_casque' ? 'avec_casque' : 'sans_casque';
    copie[index] = { classe: nouvelle, boite: ancienne.boite };
    setBoites(copie);
  }

  function retirer(index) {
    setBoites(boites.filter((boite, position) => position !== index));
  }

  return (
    <section>
      <label>
        Nouvelle boîte
        <select value={classe} onChange={(evenement) => setClasse(evenement.target.value)}>
          <option value="sans_casque">Sans casque (rouge)</option>
          <option value="avec_casque">Avec casque (vert)</option>
        </select>
      </label>
      <p>{premierCoin ? 'Choisis le coin opposé.' : 'Clique sur deux coins opposés pour encadrer une tête.'}</p>
      <PhotoBoites image={image} boites={boites} premierCoin={premierCoin} onPoint={dessiner} />
      {premierCoin && (
        <IonButton fill="clear" onClick={() => setPremierCoin(null)}>
          Annuler le point
        </IonButton>
      )}
      {boites.map((boite, index) => (
        <article key={index}>
          {index + 1}. {NOMS_CLASSES[boite.classe]}
          <IonButton size="small" onClick={() => changerClasse(index)}>
            Changer la classe
          </IonButton>
          <IonButton size="small" color="danger" onClick={() => retirer(index)}>
            Retirer
          </IonButton>
        </article>
      ))}
      <IonButton disabled={occupe || Boolean(premierCoin)} onClick={() => onEnregistrer(boites)}>
        {boites.length === 0 ? 'Enregistrer sans tête' : 'Enregistrer la correction'}
      </IonButton>
      <IonButton disabled={occupe} fill="outline" onClick={onAnnuler}>
        Annuler
      </IonButton>
    </section>
  );
}
