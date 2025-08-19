from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rutinas.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'clave_secreta_para_sesiones'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- MODELOS ---
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)

class Rutina(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dia = db.Column(db.String(50), nullable=False)
    ejercicio = db.Column(db.String(100), nullable=False)
    series = db.Column(db.Integer, nullable=False)
    repeticiones = db.Column(db.Integer, nullable=False)
    grupo_muscular = db.Column(db.String(50), nullable=False)
    dificultad = db.Column(db.String(50), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

# Modelo para dietas (prueba)
class Dieta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100))
    descripcion = db.Column(db.String(200))
    tipo = db.Column(db.String(50))   
    calorias = db.Column(db.Integer)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))



@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# --- RUTAS ---
@app.route('/')
@login_required
def index():
    rutinas = Rutina.query.filter_by(usuario_id=current_user.id).all()
    return render_template('index.html', rutinas=rutinas)

#-----DIETAS--------
@app.route('/dietas')
@login_required
def dietas():
    # Para pruebas, si no tienes dietas en DB, creamos algunas
    dietas = Dieta.query.filter_by(usuario_id=current_user.id).all()
    if not dietas:
        dietas = [
            Dieta(nombre="Keto", descripcion="Alta en grasas, baja en carbohidratos", calorias=2000, usuario_id=current_user.id),
            Dieta(nombre="Balanceada", descripcion="Equilibrio de macronutrientes", calorias=2200, usuario_id=current_user.id)
        ]
    return render_template('dietas.html', dietas=dietas)


#------------ELIMINAR DIETA------------------------------
@app.route('/eliminar_dieta/<int:id>', methods=['POST'])
@login_required
def eliminar_dieta(id):
    dieta = Dieta.query.get_or_404(id)

    # Validar que la dieta pertenezca al usuario logueado
    if dieta.usuario_id != current_user.id:
        flash("No tienes permiso para eliminar esta dieta", "danger")
        return redirect(url_for('dietas'))

    db.session.delete(dieta)
    db.session.commit()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True}), 200
    else:
        flash("Dieta eliminada correctamente", "success")
        return redirect(url_for('dietas'))


#--------------------AGREGAR DIETAS-----------------------
@app.route('/agregar_dieta', methods=['POST'])
@login_required
def agregar_dieta():
    nombre = request.form['nombre']
    tipo = request.form['tipo']
    descripcion = request.form['descripcion']

    nueva_dieta = Dieta(
        nombre=nombre,
        tipo=tipo,
        descripcion=descripcion,
        usuario_id=current_user.id
    )
    db.session.add(nueva_dieta)
    db.session.commit()
    flash("Dieta agregada correctamente.", "success")
    return redirect(url_for('dietas'))

#-----------------------MODIFICAR DIETA---------------------
@app.route('/editar_dieta/<int:id>', methods=['POST'])
@login_required
def editar_dieta(id):
    dieta = Dieta.query.get_or_404(id)
    if dieta.usuario_id != current_user.id:
        flash("No tienes permiso para editar esta dieta", "danger")
        return redirect(url_for('dietas'))

    dieta.nombre = request.form['nombre']
    dieta.tipo = request.form['tipo']
    dieta.descripcion = request.form['descripcion']
    db.session.commit()
    flash("Dieta actualizada correctamente.", "success")
    return redirect(url_for('dietas'))








#------------------------RUTINA----------------------------
@app.route('/agregar', methods=['POST'])
@login_required
def agregar():
    dia = request.form['dia']
    ejercicio = request.form['ejercicio']
    series = request.form['series']
    repeticiones = request.form['repeticiones']
    grupo_muscular = request.form['grupo_muscular']
    dificultad = request.form['dificultad']
    nueva_rutina = Rutina(
        dia=dia,
        ejercicio=ejercicio,
        series=series,
        repeticiones=repeticiones,
        grupo_muscular=grupo_muscular,
        dificultad=dificultad,
        usuario_id=current_user.id
    )
    db.session.add(nueva_rutina)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    rutina = Rutina.query.get_or_404(id)
    if rutina.usuario_id != current_user.id:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'error': 'no autorizado'}), 403
        return redirect(url_for('index'))
    db.session.delete(rutina)
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'eliminado'})
    return redirect(url_for('index'))

@app.route('/editar/<int:id>', methods=['POST'])
@login_required
def editar(id):
    rutina = Rutina.query.get_or_404(id)
    if rutina.usuario_id != current_user.id:
        return redirect(url_for('index'))
    rutina.dia = request.form['dia']
    rutina.ejercicio = request.form['ejercicio']
    rutina.series = request.form.get('series', type=int)
    rutina.repeticiones = request.form.get('repeticiones', type=int)
    rutina.grupo_muscular = request.form['grupo_muscular']
    rutina.dificultad = request.form['dificultad']
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok'})
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = Usuario.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Bienvenido de nuevo.', 'success')
            return redirect(url_for('index'))
        flash('Usuario o contraseña incorrectos.', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('login'))

@app.route('/registrar', methods=['GET', 'POST'])
def registrar():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        if not username or not password:
            flash('Usuario y contraseña son obligatorios.', 'warning')
            return redirect(url_for('registrar'))
        if Usuario.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe.', 'warning')
            return redirect(url_for('registrar'))
        nuevo_usuario = Usuario(
            username=username,
            password=generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
        )
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash('Cuenta creada correctamente. Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))
    return render_template('registrar.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
