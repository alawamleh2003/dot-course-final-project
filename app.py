from flask import Flask , render_template , request , redirect,url_for ,session
from flask_mysqldb import MySQL

app = Flask(__name__)

app.secret_key = 'inventory_secret_key_2026'

app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'inventory_db'

mysql = MySQL(app)

@app.route("/")
def login():
    lang = session.get('language' , 'ar')
    error = request.args.get("error")
    return render_template('index.html' , error = error)

@app.route("/login_validation" , methods = ['POST'])
def login_validation():
    username = request.form.get('username')
    password = request.form.get('password')

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s" , (username,password))
    user = cursor.fetchone()
    
    if user:
        return redirect(url_for('dashboard'))
    else:
        return redirect(url_for('login' , error = "Error in data"))
    


@app.route('/dashboard')
def dashboard():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM products")
    data = cursor.fetchall()
    return render_template('dashboard.html' , products = data)


@app.route("/add_product")
def add_product():
    return render_template('add.html')

@app.route("/store_product" , methods = ['POST'])
def store_product():
    name = request.form.get('name')
    price = request.form.get('price')
    quantity = request.form.get('quantity')

    cursor = mysql.connection.cursor()

    cursor.execute("INSERT INTO products (name, price , quantity) VALUES (%s , %s ,%s)" , (name,price,quantity))
    mysql.connection.commit()

    return redirect(url_for('dashboard'))

@app.route("/set_language/<lang>")
def set_language(lang):
    session['language'] = lang
    return redirect(request.referrer or url_for('index'))

@app.route("/delete_product/<int:product_id>")
def delete_product(product_id):
    cursor = mysql.connection.cursor()

    cursor.execute("DELETE FROM products WHERE id = %s" , (product_id,))
    mysql.connection.commit()

    return redirect(url_for('dashboard'))


@app.route("/edit_product/<int:product_id>")
def edit_product(product_id):
    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM products WHERE id = %s" ,(product_id,))
    products = cursor.fetchone()
    return render_template('edit.html' , product = products)

@app.route("/update_product/<int:product_id>" , methods = ['POST'])
def update_product(product_id):
    name = request.form.get('name')
    price = request.form.get('price')
    quantity = request.form.get('quantity')

    cursor = mysql.connection.cursor()
    cursor.execute("""
                   UPDATE products
                   SET name = %s, price = %s ,quantity = %s
                   WHERE id = %s
                   """,(name,price,quantity,product_id))
    mysql.connection.commit()
    return redirect(url_for('dashboard'))


if __name__ == "__main__":
    app.run(debug=True)
