# GLD Transfer — dossier de conception et garde-fous

Date de vérification réglementaire initiale : 15 décembre 2026  
Branche de travail : `gld-consolidation`

## 1. Décision d'architecture

GLD Transfer doit distinguer deux parcours qui ne partagent pas la même comptabilité opérationnelle :

1. **Contributions à GLD** : dons et contributions destinés aux fonds officiels GLD, avec affectation, reçu, rapprochement et validation dans le module financier GLD existant.
2. **Transferts P2P** : transfert d'une personne à une autre, exécuté exclusivement par un prestataire agréé/autorisé sur le corridor concerné. GLD ne reçoit, ne conserve, ne met en commun et ne règle pas les fonds des utilisateurs.

Ne pas créer de portefeuille GLD, de solde stocké, de compte de paiement utilisateur, de séquestre, de compensation ou de conservation de fonds. Ne pas demander de PIN Mobile Money, mot de passe bancaire, numéro complet de carte ou pièce d'identité dans le formulaire GLD.

## 2. Existant technique identifié

Le code GLD audité comprend déjà :
- `financial_funds` et `financial_transactions` ;
- `financial_donations`, `financial_receipts`, `financial_approvals` ;
- contrôleurs de fonds, transactions, reçus et tableau de bord financier ;
- approbation séparée par permission `approve-finance`, interdiction d'auto-approbation et contrepassation traçable ;
- `project_contributions` pour les promesses/contributions aux projets.

Les contributions de projet et les écritures financières ne doivent pas être dupliquées. La transaction comptable GLD ne doit être créée/confirmée qu'après preuve vérifiable de réception sur un compte officiel GLD et rapprochement par un responsable habilité. Une promesse ou un clic sur un bouton n'est pas une réception.

Le code audité ne montre pas de module P2P opérationnel, de connecteur prestataire, de registre de licences ou de matrice de corridors. Le registre de prestataires/corridors est donc un nouveau lot à concevoir.

## 3. Règles réglementaires — Malawi (premier pays à étudier)

Sources officielles/primaires consultées :
- Reserve Bank of Malawi, Payment Systems Act and Regulations : https://www.rbm.mw/PaymentSystems/
- Reserve Bank of Malawi, Exchange Control Legislation : https://www.rbm.mw/ExchangeControl/ExchangeControlLegislation/
- Payment Systems Act No. 15 of 2016 : https://malawilii.org/akn/mw/act/2016/15/eng@2017-12-31
- Foreign Exchange (Money Transfer Service Providers and Money Transfer Agents) Directive, 2026, Government Notice No. 63, publiée le 24 juillet 2026 : texte indexé à https://regalert.today/document/foreign-exchange-money-transfer-service-providers-and-money-transfer-agents-dire-fdeb7d4e-40ee-483a-98aa-ce9869f77316 ; l'original doit être vérifié sur le site RBM avant tout contrat ou lancement.

Points de contrôle à intégrer à la vérification juridique et partenaire :
- Le Payment Systems Act interdit l'exploitation d'un service de paiement/remittance sans licence ou autorisation RBM.
- La Directive 2026 encadre spécifiquement les money transfer service providers et agents, avec licence/autorisation, diligence, contrats, publication de la liste, renouvellement et contrôle des points de service.
- La Directive 2026 prévoit notamment des plafonds et règles de change pour les prestataires/agents relevant de son champ, ainsi que des obligations de reçus, d'enregistrement et de reporting. Ces limites ne doivent pas être codées comme limites universelles GLD : elles doivent être vérifiées pour le statut, le rôle et le corridor du prestataire contractuel.
- Les prestataires/agents concernés doivent appliquer des contrôles AML/CFT/CPF et une diligence client avant transaction, conserver certains dossiers au moins sept ans et assurer une piste d'audit.
- La Directive interdit notamment à ces opérateurs de prendre des dépôts, tenir des comptes clients ou agir comme gardiens des fonds des clients. GLD ne doit donc pas reproduire ces fonctions via une application ou un « wallet ».

**Statut des prestataires :** aucune marque ne doit être affichée comme partenaire agréé GLD tant que l'entité juridique, la catégorie de licence, la période de validité, les pays/corridors, le rôle (prestataire ou agent), l'accord contractuel et l'autorisation locale applicable n'ont pas été vérifiés sur des sources réglementaires à jour. Une ancienne liste ou une publicité commerciale ne suffit pas.

## 4. Parcours fonctionnels prévus

### A. Contributions GLD
1. Choix du fonds/projet officiel publié.
2. Affichage de l'entité bénéficiaire officielle, du pays, de la devise et des moyens de paiement autorisés.
3. Redirection vers le canal officiel d'un prestataire contractuel ou instructions vérifiées par GLD.
4. Retour d'une référence fournisseur vérifiable (webhook signé ou rapprochement bancaire sécurisé).
5. Statut distinct : initié chez le prestataire, en attente de confirmation, reçu à rapprocher, rapproché, rejeté/expiré, remboursé/contrepassé.
6. Création/approbation de l'écriture GLD et émission du reçu officiel uniquement après rapprochement.
7. Historique et preuve consultables selon les permissions et règles de confidentialité.

### B. Transfert P2P
1. Sélection du pays d'envoi, du pays de réception et de la devise.
2. Affichage des prestataires/corridors autorisés et réellement disponibles.
3. Demande de devis au prestataire ; affichage de montant envoyé, frais, taux, montant reçu, délai et conditions.
4. Le client est transféré vers le parcours sécurisé du prestataire, ou une API certifiée est utilisée après contrat et audit.
5. Le prestataire effectue KYC, AML/CFT/CPF, contrôle sanctions et traitement des fonds.
6. GLD reçoit uniquement les événements minimaux nécessaires : référence opaque, statut, horodatage, corridor et montants non sensibles si légalement permis.
7. Le statut « terminé » n'est affiché qu'après confirmation serveur authentifiée du prestataire.

## 5. Registre administratif requis avant intégration

Chaque prestataire doit avoir :
- nom légal, marque, pays d'incorporation et identifiants de registre ;
- régulateur, type de licence, numéro, statut, date d'émission et d'expiration ;
- lien vers la preuve réglementaire, date de vérification, vérificateur et prochaine revue ;
- rôle contractuel de GLD, contrat signé et période de validité ;
- services autorisés, pays d'envoi/réception, devises, moyens de paiement ;
- politique KYC/AML, protection des données, sécurité, gestion des plaintes et remboursements ;
- sandbox/API docs, webhooks signés, mécanisme d'idempotence, SLA, support et rapprochement.

Un corridor doit être bloqué par défaut et ne passer à « activé » qu'après validation de chaque côté du corridor, des devises, des règles de change, du prestataire/agent, des limites, des frais, des conditions de remboursement et des avis juridiques locaux.

## 6. Sécurité, données et audit

- Aucune donnée de carte, PIN, identifiant bancaire complet ou document KYC ne transite par GLD.
- Aucun secret API dans le dépôt, le navigateur ou les journaux ; secrets dans les variables Railway uniquement après signature d'un accord et intégration approuvée.
- Webhooks : signature cryptographique, horodatage, anti-rejeu, idempotence, allowlist si disponible, journal d'événement immuable.
- Ne jamais faire confiance à un statut envoyé par le navigateur.
- Pas de statut « payé » basé sur capture d'écran, SMS fourni par l'utilisateur ou simple retour de redirection.
- Séparer environnements sandbox et production ; les clés et données ne sont jamais partagées.
- Contrôles d'accès par rôle et périmètre pays ; séparation des tâches ; journalisation des opérations administratives.
- Conserver les écritures, reçus et preuves comptables selon les obligations applicables ; aucune suppression destructive de transactions validées.

## 7. Phases de réalisation

1. **Phase informative (maintenant)** : page GLD Transfer expliquant les deux parcours et signalant clairement que les transactions ne sont pas encore ouvertes.
2. **Phase conformité/registre** : registre interne des prestataires, preuves de licence, corridors, échéances et validations.
3. **Phase sandbox** : connexion technique à un prestataire contractuel en mode test uniquement ; tests de devis, idempotence, webhooks, erreurs, remboursements et rapprochement.
4. **Phase pilote** : uniquement après avis juridique local, contrat, autorisations, tests de sécurité et accord explicite de GLD.
5. **Phase production** : activation contrôlée par pays/corridor, surveillance et procédure d'arrêt d'urgence.

## 8. Critères de lancement — aucun raccourci

Aucun transfert réel tant que tous les points suivants ne sont pas validés :
- avis juridique par pays et rôle exact de GLD ;
- licence/autorisation vérifiée pour chaque prestataire et agent concerné ;
- contrat, responsabilités, règlement des litiges et protection des utilisateurs ;
- audit de sécurité, tests de fraude et conformité données ;
- devis en temps réel fiable, transparence des frais et taux ;
- webhooks vérifiés, rapprochement et gestion des erreurs ;
- plan de support, réclamations, remboursements et incident ;
- approbation formelle de GLD.

Ce document est une spécification technique et un registre de contrôles, pas un avis juridique ni une autorisation d'exercer.
