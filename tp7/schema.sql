/* Script SQL à exécuter avec le client SQL (cmd ou Workbench) avant de lancer app.py */

/* Création de la base de données db_persons (Exercice 4, cours ch7 slides 33 et 39 : LDD CREATE) */
CREATE DATABASE IF NOT EXISTS db_persons;

/* Sélection de la base de données (Exercice 7) */
USE db_persons;

/* Création de la table person avec le schéma demandé (Exercice 6, cours ch7 slides 19 et 39) */
CREATE TABLE IF NOT EXISTS person (id INT PRIMARY KEY,
                                   nom VARCHAR(20),
                                   prenom VARCHAR(20),
                                   points FLOAT);

/* Insertion de 3 lignes de départ (Exercice 10, cours ch7 slides 43 et 46 : LMD INSERT) */
INSERT INTO person VALUES (1, "nom1", "prenom1", 5);
INSERT INTO person VALUES (2, "nom2", "prenom2", 10);
INSERT INTO person VALUES (3, "nom3", "prenom3", 15);
