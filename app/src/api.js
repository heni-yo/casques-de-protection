import { Capacitor } from '@capacitor/core';

const adresseParDefaut = Capacitor.isNativePlatform() ? 'http://10.0.2.2:8000' : 'http://localhost:8000';

// Le navigateur conserve la session entre deux ouvertures de l’application.
export const session = {
  serveur: localStorage.getItem('serveur') || adresseParDefaut,
  jeton: localStorage.getItem('jeton') || '',
  utilisateur: JSON.parse(localStorage.getItem('utilisateur') || 'null'),
};

export function ouvrirSession(serveur, jeton, utilisateur) {
  Object.assign(session, { serveur, jeton, utilisateur });
  localStorage.setItem('serveur', serveur);
  localStorage.setItem('jeton', jeton);
  localStorage.setItem('utilisateur', JSON.stringify(utilisateur));
}

export function fermerSession() {
  session.jeton = '';
  session.utilisateur = null;
  localStorage.removeItem('jeton');
  localStorage.removeItem('utilisateur');
}

// Toutes les requêtes passent ici pour transmettre le jeton à FastAPI.
export async function appeler(chemin, options = {}) {
  let reponse;
  try {
    reponse = await fetch(session.serveur + chemin, {
      ...options,
      headers: { Authorization: `Bearer ${session.jeton}`, ...options.headers },
    });
  } catch {
    throw new Error("Serveur injoignable : vérifiez le réseau et l'adresse du serveur");
  }

  if (reponse.status === 401 && session.jeton) {
    fermerSession();
    window.location.reload();
  }
  if (!reponse.ok) {
    const corps = await reponse.json().catch(() => ({}));
    throw new Error(typeof corps.detail === 'string' ? corps.detail : `Erreur ${reponse.status}`);
  }
  return reponse;
}

export async function lireJson(chemin) {
  const reponse = await appeler(chemin);
  return reponse.json();
}

export async function envoyerJson(chemin, donnees) {
  const reponse = await appeler(chemin, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(donnees),
  });
  return reponse.json();
}

// Une photo est un fichier. On la transmet dans un formulaire avec son identifiant.
export async function envoyerPhoto(photo, id, date) {
  const formulaire = new FormData();
  formulaire.append('fichier', photo, photo.name || 'photo.jpg');
  formulaire.append('id_client', id);
  if (date) {
    formulaire.append('date_capture', date);
    formulaire.append('provenance_date', 'horloge_telephone');
  }
  const reponse = await appeler('/images', { method: 'POST', body: formulaire });
  return reponse.json();
}

// Le serveur renvoie les détections ou la raison de l'échec.
export function analyserPhoto(imageId, idClient = crypto.randomUUID()) {
  return envoyerJson('/images/' + imageId + '/analyses', { id_client: idClient });
}

export const dateLocale = (texte) =>
  texte ? new Date(texte).toLocaleString('fr-CA', { timeZone: 'America/Toronto' }) : 'inconnue';

export const NOMS_CLASSES = { sans_casque: 'Tête sans casque', avec_casque: 'Tête avec casque' };
export const COULEURS = { sans_casque: 'red', avec_casque: 'lime' };
export const NOMS_EVENEMENTS = {
  image_recue: 'Image reçue',
  analyse_demandee: 'Analyse demandée',
  analyse_terminee: 'Analyse terminée',
  analyse_echec: 'Analyse en échec',
  correction: 'Correction',
  validation: 'Validation',
  signalement: 'Signalement',
  compte_cree: 'Compte créé',
};
export const NOMS_ETATS = {
  en_attente: 'En attente',
  en_cours: 'En cours',
  termine: 'Terminé',
  echec: 'Échec',
  sans_analyse: 'Sans analyse',
};
