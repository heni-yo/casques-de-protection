import {
  IonApp,
  IonIcon,
  IonLabel,
  IonRouterOutlet,
  IonTabBar,
  IonTabButton,
  IonTabs,
  setupIonicReact,
} from '@ionic/react';
import { IonReactRouter } from '@ionic/react-router';
import { camera, images, list, people } from 'ionicons/icons';
import { useState } from 'react';
import { Navigate, Route } from 'react-router-dom';

import { session } from './api';
import Capture from './pages/Capture';
import Comptes from './pages/Comptes';
import Connexion from './pages/Connexion';
import FicheImage from './pages/FicheImage';
import Galerie from './pages/Galerie';
import Journal from './pages/Journal';

import '@ionic/react/css/core.css';
import '@ionic/react/css/normalize.css';
import '@ionic/react/css/structure.css';
import '@ionic/react/css/typography.css';
import '@ionic/react/css/padding.css';
import '@ionic/react/css/palettes/dark.system.css';
import './theme/variables.css';

setupIonicReact();

const App = () => {
  const [utilisateur, setUtilisateur] = useState(session.utilisateur);
  // Sans connexion, seule la page de connexion est visible.
  if (!utilisateur) {
    return (
      <IonApp>
        <Connexion onConnexion={setUtilisateur} />
      </IonApp>
    );
  }

  // Un administrateur gère les comptes. Les deux autres rôles peuvent envoyer des photos.
  const admin = utilisateur.role === 'administrateur';
  return (
    <IonApp>
      <IonReactRouter>
        <IonTabs>
          <IonRouterOutlet>
            <Route path="/images" element={<Galerie utilisateur={utilisateur} />} />
            <Route path="/images/:numero" element={<FicheImage utilisateur={utilisateur} />} />
            <Route path="/capture" element={admin ? <Navigate to="/images" replace /> : <Capture />} />
            <Route path="/journal" element={<Journal />} />
            <Route path="/comptes" element={admin ? <Comptes /> : <Navigate to="/images" replace />} />
            <Route path="*" element={<Navigate to="/images" replace />} />
          </IonRouterOutlet>
          <IonTabBar slot="bottom">
            <IonTabButton tab="images" href="/images">
              <IonIcon icon={images} />
              <IonLabel>Images</IonLabel>
            </IonTabButton>
            {!admin && (
              <IonTabButton tab="capture" href="/capture">
                <IonIcon icon={camera} />
                <IonLabel>Capture</IonLabel>
              </IonTabButton>
            )}
            <IonTabButton tab="journal" href="/journal">
              <IonIcon icon={list} />
              <IonLabel>Journal</IonLabel>
            </IonTabButton>
            {admin && (
              <IonTabButton tab="comptes" href="/comptes">
                <IonIcon icon={people} />
                <IonLabel>Comptes</IonLabel>
              </IonTabButton>
            )}
          </IonTabBar>
        </IonTabs>
      </IonReactRouter>
    </IonApp>
  );
};

export default App;
