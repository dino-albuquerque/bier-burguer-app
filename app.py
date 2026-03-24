import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Configuração do Banco e da Pasta de Fotos
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:1234@localhost/bier_burguer_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/img'

db = SQLAlchemy(app)

# Modelo do Produto (Agora com a coluna imagem que você criou no MySQL)
class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.String(255))
    preco = db.Column(db.Float, nullable=False)
    imagem = db.Column(db.String(255)) 

@app.route('/')
def index():
    cardapio = Produto.query.all()
    return render_template('cardapio.html', produtos=cardapio)

@app.route('/admin')
def admin():
    produtos = Produto.query.all()
    return render_template('admin.html', produtos=produtos)

@app.route('/add', methods=['POST'])
def add():
    nome = request.form.get('nome')
    descricao = request.form.get('descricao')
    preco = request.form.get('preco')
    foto = request.files.get('foto')
    
    if foto:
        nome_arquivo = secure_filename(foto.filename)
        # Salva o arquivo na pasta static/img
        foto.save(os.path.join(app.config['UPLOAD_FOLDER'], nome_arquivo))
    else:
        nome_arquivo = "default.jpg"

    novo_p = Produto(nome=nome, descricao=descricao, preco=float(preco), imagem=nome_arquivo)
    db.session.add(novo_p)
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/delete/<int:id>')
def delete(id):
    p = Produto.query.get(id)
    db.session.delete(p)
    db.session.commit()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
