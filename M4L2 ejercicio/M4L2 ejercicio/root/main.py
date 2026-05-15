from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
# Clave secreta necesaria para usar session (memoria del navegador)
app.secret_key = 'mi_clave_secreta_super_segura'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Tabla de la clase pasada (Actualizada con user_email)
class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)
    user_email = db.Column(db.String(100), nullable=False)

    def __init__(self, title, subtitle, text, user_email):
        self.title = title
        self.subtitle = subtitle
        self.text = text
        self.user_email = user_email

# ==========================================
# TICKET #1: CREAR LA TABLA DE USUARIOS
# ==========================================
class User(db.Model):
    # TODO: Declara id (Integer, PK), email (String 100) y password (String 100)
    # No olvides poner nullable=False en email y password.
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)

    def __init__(self, email, password):
        self.email = email
        self.password = password

# TICKET #2: INICIALIZAR LA BASE DE DATOS (RECUERDA BORRAR EL .DB VIEJO)
# TODO: Escribe el bloque with app.app_context() aquí:
with app.app_context():
    db.create_all()


# ==========================================
# TICKET #4: IMPLEMENTAR LOGIN (POST)
# ==========================================
@app.route('/', methods=['GET','POST'])
@app.route('/login', methods=['GET','POST'])
def login():
    error = ''
    if request.method == 'POST':
        form_email = request.form['email']
        form_password = request.form['password']
            

        users_db = User.filter_by(email=form_email, password=form_password).all()
        
        if users_db:
            session['email'] = form_email
            return redirect('/index')
        else:
            error = "usuario o contraseña incorrectos"


    return render_template('login.html', error=error)


# ==========================================
# TICKET #3: IMPLEMENTAR REGISTRO
# ==========================================
@app.route('/reg', methods=['GET','POST'])
def reg():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # TODO: Crea el nuevo usuario, agrégalo (add) y guárdalo (commit)

        nuevo_usuario = User(email=email, password=password)
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        return redirect('/login')
    return render_template('registration.html')


@app.route('/index')
def index():
    # Protección de ruta: Si no hay email en session, al login de una.
    if 'email' not in session:
        return redirect('/login')
        
    # TODO TICKET #4 (Extra): Filtrar para que solo vea SUS tarjetas
    # Pista: Reemplaza .all() por .filter_by(user_email=session['email']).all()
    cards = Card.query.order_by(Card.id).all()
    return render_template('index.html', cards=cards)


@app.route('/form_create', methods=['GET','POST'])
def form_create():
    if 'email' not in session: return redirect('/login')
    
    if request.method == 'POST':
        title =  request.form['title']
        subtitle =  request.form['subtitle']
        text =  request.form['text']

        # TODO TICKET #4 (Extra): Asignar el email del usuario logueado
        # Pista: Cambia el correo de texto por session['email']
        card = Card(title=title, subtitle=subtitle, text=text, user_email="correo@temporal.com")

        db.session.add(card)
        db.session.commit()
        return redirect('/index')
    return render_template('create_card.html')

# Rutas de apoyo ya listas
@app.route('/card/<int:id>')
def card(id):
    if 'email' not in session: return redirect('/login')
    card = Card.query.get_or_404(id)
    return render_template('card.html', card=card)

@app.route('/create')
def create():
    if 'email' not in session: return redirect('/login')
    return render_template('create_card.html')

@app.route('/logout')
def logout():
    session.pop('email', None)
    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True)