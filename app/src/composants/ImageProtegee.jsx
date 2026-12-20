import { IonSpinner } from '@ionic/react';
import { useEffect, useState } from 'react';

import { appeler } from '../api';

const ImageProtegee = ({ chemin, alt }) => {
  const [adresse, setAdresse] = useState('');
  const [erreur, setErreur] = useState('');

  useEffect(() => {
    let actif = true;
    let url;

    async function charger() {
      try {
        // appeler() envoie le jeton. La balise img utilise ensuite une adresse locale.
        const reponse = await appeler(chemin);
        const photo = await reponse.blob();
        if (!actif) return;
        url = URL.createObjectURL(photo);
        setAdresse(url);
        setErreur('');
      } catch (erreur) {
        if (actif) setErreur(erreur.message);
      }
    }

    charger();
    return () => {
      // Quand on quitte la photo, le navigateur peut libérer sa mémoire.
      actif = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [chemin]);

  if (erreur) return <span role="alert">{erreur}</span>;
  return adresse ? <img src={adresse} alt={alt} /> : <IonSpinner />;
};

export default ImageProtegee;
