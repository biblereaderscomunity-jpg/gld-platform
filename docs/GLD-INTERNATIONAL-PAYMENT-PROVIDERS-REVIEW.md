# GLD — Évaluation des passerelles de contribution internationales

Date de revue documentaire : 19 décembre 2026  
Branche de travail : `gld-international-payment-providers-review`  
Périmètre : contributions financières destinées exclusivement à God's Life Demonstration (GLD).  
Statut : étude de prestataires ; aucun compte marchand, contrat, moyen de paiement ou corridor GLD n'est activé.

## 1. Besoin fonctionnel confirmé

GLD doit offrir un parcours de contribution international unique, qui présente les moyens réellement disponibles selon le pays du contributeur :

- RDC : priorité à Airtel Money, avec M-Pesa et Orange Money comme alternatives locales.
- Cartes : Visa et Mastercard internationales ; American Express et UnionPay uniquement si le prestataire les confirme pour le compte GLD.
- Banque : virement bancaire / EFT / paiement bancaire en ligne lorsqu'ils sont disponibles dans le pays concerné et vers l'entité bénéficiaire GLD.
- Autres portefeuilles : seulement ceux que le prestataire contractuel confirme pays par pays.
- Devises : USD et CDF à étudier en priorité pour la RDC ; devise de règlement et frais à confirmer pour chaque compte marchand.

Le pays de référence initial est la RDC. Le Malawi est inclus dans l'étude réglementaire déjà documentée. La nationalité congolaise déclarée par le responsable du projet ne vaut pas preuve de résidence, de présence, d'éligibilité KYC ni d'autorisation commerciale dans un pays.

## 2. Prestataires à contacter en priorité

| Prestataire | Couverture annoncée pertinente | Intérêt pour GLD | Statut GLD |
|---|---|---|---|
| MaishaPay RDC — M-Gateway / M-Checkout | En RDC, le site annonce Airtel Money, M-Pesa, Orange Money, Visa et Mastercard ; USD et CDF. Sa page RDC mentionne également American Express, UnionPay, liens de paiement et virements/règlements bancaires. | Premier candidat pour un compte marchand RDC combinant Airtel et cartes internationales dans une même expérience. | `pending_verification` |
| CinetPay Collect | Annonce la collecte dans 10 pays africains dont la RDC ; cartes depuis 195 pays ; moyens locaux variables selon pays, dont Airtel Money dans les pays où disponible. | Candidat complémentaire pour élargir les cartes internationales et les marchés africains ; ne pas présumer de collecte locale au Malawi. | `pending_verification` |
| DPO Pay / Network | Annonce cartes Visa/Mastercard/AmEx, Mobile Money (dont Airtel selon pays), et EFT/virements locaux dans certains marchés ; présence annoncée dans plus de 20 pays africains. | Candidat d'agrégation multi-pays ; demander confirmation écrite de la RDC et du Malawi, des moyens entrants et du règlement vers GLD. | `pending_verification` |
| Flutterwave Malawi | Page tarifaire Malawi : cartes locales et internationales acceptées, paiements annoncés depuis le monde entier ; transferts sortants vers banques et Mobile Money. La documentation consultée ne confirme pas l'encaissement entrant Airtel au Malawi. | Candidat pour encaisser les cartes internationales si GLD possède une entité et un compte marchand admissibles au Malawi ; ne pas le présenter comme solution Airtel RDC. | `pending_verification` |

## 3. Sources officielles des prestataires

1. MaishaPay RDC — présentation et moyens annoncés : https://maishapay.net/cd/?lang=fr
2. MaishaPay RDC — tarifs publiés : https://maishapay.net/cd/tarif?lang=fr
3. MaishaPay RDC — M-Checkout : https://maishapay.net/cd/checkout?lang=fr
4. CinetPay Collect — pays et moyens annoncés : https://cinetpay.com/products/payments
5. DPO Pay — moyens de paiement et disponibilité selon le marché : https://docs.dpopay.com/dpo-pay-by-network/docs/payment-methods-currencies
6. DPO Group — moyens de paiement : https://dpogroup.com/payment-methods/
7. Flutterwave Malawi — tarifs de collecte : https://flutterwave.com/mw/pricing
8. Flutterwave — réseaux Mobile Money par pays : https://flutterwave.com/mw/support/payment-methods/pay-with-mobile-money

Les informations des pages commerciales constituent des déclarations du fournisseur, pas une preuve d'éligibilité de GLD, de licence dans chaque pays, de contrat, de disponibilité d'un corridor ni de règlement vers un compte GLD.

## 4. Décision d'architecture recommandée

- Construire un checkout GLD unique avec sélection du pays et de la devise.
- Priorité d'étude : MaishaPay RDC pour Airtel Money + autres wallets RDC + cartes internationales.
- Prévoir un adaptateur prestataire indépendant afin de pouvoir ajouter CinetPay, DPO Pay ou Flutterwave sans reconstruire le parcours public.
- Le moteur n'affiche que les moyens que le compte marchand GLD et le prestataire confirment pour le pays et la devise choisis.
- Pour les cartes, la saisie et l'authentification doivent se dérouler chez le prestataire (page hébergée/tokenisation certifiée), jamais dans les formulaires GLD.
- Pour les virements, afficher uniquement les coordonnées bancaires officielles GLD vérifiées et les instructions du prestataire/banque ; ne jamais promettre qu'un compte bancaire quelconque peut payer.
- Ne jamais demander au contributeur son PIN Mobile Money, son mot de passe bancaire, le numéro complet de sa carte ou ses identifiants bancaires.
- Les fonds doivent être versés directement au compte marchand / compte bancaire officiel GLD prévu au contrat. GLD ne doit pas devenir un portefeuille, un service P2P, un séquestre ou un gardien de fonds.

## 5. Vérifications obligatoires avant de choisir et connecter

Pour chaque candidat, obtenir une réponse écrite et conserver les preuves dans le registre GLD :

1. Entité juridique exacte qui contractera avec GLD et pays où elle est autorisée à opérer.
2. Acceptation d'une organisation GLD à but non lucratif / religieuse, documents requis et pays d'enregistrement admissibles.
3. Acceptation des contributions/dons et règles de lutte contre le blanchiment, sanctions, remboursements et litiges.
4. Disponibilité effective de chaque méthode entrante : Airtel RDC, M-Pesa RDC, Orange Money RDC, Visa, Mastercard, AmEx, UnionPay, EFT et virements.
5. Pays d'émission des cartes acceptés et règles 3-D Secure.
6. Pays d'origine des contributeurs, devises de paiement, devise de règlement, taux de change, frais, minimums, plafonds et délais.
7. Banque et pays vers lesquels le prestataire peut régler les fonds GLD ; titulaire exact du compte bénéficiaire exigé.
8. Licence/régime applicable, preuves réglementaires et autorisations dans chaque juridiction du parcours.
9. Contrat signé, SLA, support, réclamations, remboursements et procédure de rapprochement.
10. API documentée, sandbox, webhooks signés, idempotence, notifications et rapprochement serveur-à-serveur.

## 6. Règles de publication et d'activation

- Tous les candidats ci-dessus restent `pending_verification`.
- Aucun logo ne doit être présenté comme partenaire GLD avant contrat et vérification.
- Aucun bouton « Payer » ou lien de paiement réel n'est affiché avant validation.
- Aucun tarif, délai, taux de change, pays ou plafond ne doit être recopié dans le checkout comme engagement GLD sans confirmation contractuelle.
- Les essais éventuels se font en sandbox uniquement, sans argent réel.
- Le passage en production exige les validations juridiques, réglementaires, contractuelles, techniques et l'approbation GLD par un second administrateur habilité.
- Les transactions comptables GLD et reçus officiels ne sont créés qu'après confirmation authentifiée du prestataire et rapprochement sur le compte officiel GLD.

## 7. Prochaine phase technique

1. Utiliser le registre des prestataires et corridors déjà présent dans GLD ; ne pas créer un second registre parallèle.
2. Saisir les quatre candidats comme dossiers `pending_verification`, avec leurs sources et dates de revue.
3. Préparer un adaptateur checkout multi-prestataire en mode désactivé / sandbox.
4. Effectuer les tests de statut, webhooks, doublons, erreurs, remboursements et rapprochement.
5. Activer uniquement les méthodes effectivement approuvées pour GLD, pays par pays.

**Garde-fou de déploiement :** cette note est documentaire. Elle ne modifie aucune table de production, aucun secret Railway, aucun compte bancaire, aucun contrat, aucun paiement réel et aucun ZIP original.
