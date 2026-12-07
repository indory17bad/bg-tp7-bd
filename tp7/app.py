# Import de Flask, render_template, request et redirect (Flask : ch6 slide 98 ; render_template : ch6 slide 113 ; request : ch6 slides 125 et 132 ; redirect : exercice 12, ch7 slide 33)
from flask import Flask, render_template, request, redirect

# Import de la fonction MySQL du connecteur flask_mysql "flaskext.mysql" (ch7 slide 98)
from flaskext.mysql import MySQL

# Import du module json pour encoder les données en JSON (ch6 slides 33 et 50)
import json

# Step_1 : instanciation de l'application Flask (ch6 slide 99 ; ch7 slide 97)
app = Flask(__name__)

# Step_2 : création d'une instance du connecteur Flask_MySQL (ch7 slide 99)
mysql = MySQL()

# Step_4 : configuration du connecteur : serveur local, port 3306, utilisateur root, base db_persons (ch7 slides 101 et 102 ; TP7 slide 2)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Step_3 : initialisation du connecteur avec la configuration de l'application Flask (ch7 slide 100)
mysql.init_app(app)


# Fonction qui affiche un nombre sans ".0" quand il est entier, car la colonne points est de type FLOAT (fonction : ch6 slide 41 ; condition : ch6 slide 35)
def formater(valeur):
    # Une valeur vide (NULL en SQL) est remplacée par 0 (condition, ch6 slide 35)
    if valeur is None:
        return 0
    # Si le nombre est entier (ex. 5.0), on le retourne en entier (condition, ch6 slide 35)
    if float(valeur) == int(float(valeur)):
        return int(float(valeur))
    # Sinon on garde le nombre décimal
    return float(valeur)


# Route "/" : lecture des personnes dans la base (route : ch6 slide 105 ; SELECT : ch7 slides 45 et 46 ; route /listPersons : ch7 slide 103)
@app.route('/')
def index():
    # Connexion à la base de données (ch7 slide 103)
    conn = mysql.connect()
    # Création d'un curseur pour exécuter les requêtes SQL (ch7 slide 103)
    cursor = conn.cursor()
    # Exécution de la requête SELECT qui lit toutes les lignes de la table person (LMD, ch7 slide 46)
    cursor.execute("SELECT id, nom, prenom, points FROM person ORDER BY id")
    # Récupération de toutes les lignes sous forme de tuple de tuples (ch7 slide 33 de l'exercice 12 : fetchall)
    data = cursor.fetchall()
    # Fermeture du curseur et de la connexion
    cursor.close()
    conn.close()

    # Calcul du nombre de lignes avec len (ch6 slide 26)
    lignes = len(data)
    # Calcul du total des points avec une boucle for (boucle : ch6 slide 38)
    points = 0
    for ligne in data:
        points = points + formater(ligne[3])

    # Retour du template index.html avec les valeurs en paramètres (render_template : ch6 slides 113 et 126 ; templates : ch6 slide 115)
    return render_template('index.html', data=data, lignes=lignes, points=points)


# Route "/formAdd" : affiche le formulaire d'ajout (route : ch6 slide 105 ; render_template : ch6 slide 113)
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


# Route "/addPerson" : insertion dans la base, reçoit les données en POST (méthode POST : ch6 slides 131 et 132 ; INSERT : ch7 slides 46 et 108)
@app.route('/addPerson', methods=['POST'])
def addPerson():
    # Récupération des champs du formulaire avec request.form (ch6 slide 132)
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Vérification des champs avant l'insertion (conditions : ch6 slides 35 et 36)
    try:
        points = float(points)
    except ValueError:
        # Points invalides : on retourne à l'accueil sans insérer
        return redirect('/')
    if nom.strip() == '' or prenom.strip() == '':
        return redirect('/')

    # Connexion à la base de données (ch7 slide 103)
    conn = mysql.connect()
    # Création d'un curseur (ch7 slide 103)
    cursor = conn.cursor()

    # Récupération du plus grand id de la table person (max(id), exercice 12 : ch7 slide 33)
    cursor.execute("SELECT MAX(id) FROM person")
    max_ID = cursor.fetchall()[0][0]
    # Si la table est vide, max(id) vaut None (condition : ch6 slide 35)
    if max_ID is None:
        max_ID = 0
    # Le nouvel id est le dernier id + 1 (opérateur arithmétique : ch6 slide 34)
    new_ID = max_ID + 1

    # Exécution de la requête INSERT (LMD : ch7 slide 46) avec des paramètres %s pour éviter les injections SQL
    cursor.execute("INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
                   (new_ID, nom.strip(), prenom.strip(), points))
    # Confirmation de la requête avec commit (exercice 12 : ch7 slide 33)
    conn.commit()
    cursor.close()
    conn.close()

    # Retour à la page d'accueil (redirect : ch7 slide 33)
    return redirect('/')


# Route "/formUpdate" : affiche le formulaire de mise à jour (route : ch6 slide 105 ; render_template : ch6 slide 113)
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


# Route "/updatePerson" : mise à jour d'une ligne, reçoit les données en POST (méthode POST : ch6 slides 131 et 132 ; UPDATE : ch7 slides 46 et 111)
@app.route('/updatePerson', methods=['POST'])
def updatePerson():
    # Récupération des champs du formulaire avec request.form (ch6 slide 132)
    id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Vérification des champs avant la mise à jour (conditions : ch6 slides 35 et 36)
    try:
        id = int(id)
        points = float(points)
    except ValueError:
        # id ou points invalides : retour à l'accueil sans modifier
        return redirect('/')
    if nom.strip() == '' or prenom.strip() == '':
        return redirect('/')

    # Connexion et curseur (ch7 slide 103)
    conn = mysql.connect()
    cursor = conn.cursor()

    # Exécution de la requête UPDATE sur la ligne qui a cet id (LMD : ch7 slide 46)
    cursor.execute("UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s",
                   (nom.strip(), prenom.strip(), points, id))
    # Confirmation de la requête (ch7 slide 33)
    conn.commit()
    cursor.close()
    conn.close()

    # Retour à la page d'accueil (redirect : ch7 slide 33)
    return redirect('/')


# Route "/formDelete" : affiche le formulaire de suppression (route : ch6 slide 105 ; render_template : ch6 slide 113)
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


# Route "/deletePerson" : suppression d'une ligne, reçoit les données en POST (méthode POST : ch6 slides 131 et 132 ; DELETE : ch7 slides 46 et 111)
@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    # Récupération du champ valId avec request.form (ch6 slide 132)
    id = request.form['valId']

    # Vérification que l'id est un nombre (conditions : ch6 slides 35 et 36)
    if not id.strip().isdigit():
        return redirect('/')

    # Connexion et curseur (ch7 slide 103)
    conn = mysql.connect()
    cursor = conn.cursor()

    # Exécution de la requête DELETE sur la ligne qui a cet id (LMD : ch7 slide 46)
    cursor.execute("DELETE FROM person WHERE id=%s", (int(id),))
    # Confirmation de la requête (ch7 slide 33)
    conn.commit()
    cursor.close()
    conn.close()

    # Retour à la page d'accueil (redirect : ch7 slide 33)
    return redirect('/')


# Route "/dataJson" : affiche le JSON des données (route : ch6 slide 105 ; JSON : ch6 slide 33)
@app.route('/dataJson')
def dataJson():
    # Lecture des personnes dans la base (SELECT : ch7 slide 46)
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT nom, prenom, points FROM person ORDER BY id")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    # Construction de la liste de dictionnaires persons avec une boucle for (liste de dictionnaires : ch6 slide 32 ; boucle : ch6 slide 38)
    persons = []
    points = 0
    for r in rows:
        persons.append({"nom": r[0], "prenom": r[1], "points": formater(r[2])})
        points = points + formater(r[2])
    lignes = len(persons)

    # Encodage des 3 variables persons, lignes et points en JSON (dictionnaire : ch6 slide 31 ; JSON : ch6 slide 33)
    monJson = json.dumps({"data": persons, "lignes": lignes, "points": points}, ensure_ascii=False)

    # Retour de dataJson.html avec le JSON en paramètre (render_template : ch6 slides 113 et 126)
    return render_template('dataJson.html', monJson=monJson)


# Lancement du serveur local sur le port 5000 (ch6 slides 91 à 96 ; structure d'un programme : ch6 slide 56)
if __name__ == '__main__':
    app.run(debug=True)
