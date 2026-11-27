from flask import Flask, redirect, render_template, request, session
from conexao import conectar
from datetime import timedelta

app = Flask("__name__")

app.secret_key = "SAEB"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

@app.route("/")
@app.route("/principal")
def principal():
    return render_template("main.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    if request.method == "POST":
        login = request.form.get("login")
        senha = request.form.get("senha")

        conexao, cursor = conectar()
        cursor.execute("""
                        SELECT login FROM usuario
                        WHERE login = %s
                        AND senha = %s

                    """,[login, senha])
        usuario = cursor.fetchone()

        if usuario:
            session["usuario"] = usuario
            session.permanent = True
            return redirect("/principal")
        else:
            return "USUARIO OU SENHA INCORRETA"


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/responsavel", methods=["GET", "POST"])
def responsavel():
    if request.method == "GET":
        busca = request.args.get("busca")
        if busca:
            conexao, cursor = conectar()
            cursor.execute("""
                                SELECT idresponsavel, nome, cpf FROM responsavel
                                WHERE nome LIKE %s
                            """, [f"%{busca}%"])
            responsaveis = cursor.fetchall()
            conexao.close()
            return render_template("responsavel.html", responsaveis=responsaveis)
        
        conexao, cursor = conectar()
        cursor.execute("""
                            SELECT idresponsavel, nome, cpf FROM responsavel
                        
                    """)
        responsaveis = cursor.fetchall()
        conexao.close()
        return render_template("responsavel.html", responsaveis = responsaveis)

    if request.method == "POST":
        nome = request.form.get("nome")
        cpf = request.form.get("cpf")

        conexao, cursor = conectar()
        cursor.execute("""
                        INSERT INTO responsavel (nome, cpf)
                        VALUES (%s, %s);
                    """, [nome, cpf])
        conexao.commit()
        conexao.close()
        return redirect("/responsavel")

@app.route("/excluir_responsavel/<idresponsavel>", methods=["POST"])
def excluir_responsavel(idresponsavel):
    conexao, cursor = conectar()
    cursor.execute("""
                    DELETE FROM responsavel
                    WHERE idresponsavel = %s
                """, [idresponsavel])
    conexao.commit()
    conexao.close()
    return redirect("/responsavel")

@app.route("/alterar_responsavel", methods=["POST"])
def alterar_responsavel():
    idresponsavel = request.form.get("idresponsavel")
    nome = request.form.get("nome")
    cpf = request.form.get("cpf")

    conexao, cursor = conectar()
    cursor.execute("""
                    UPDATE responsavel
                    SET nome = %s, cpf = %s
                    WHERE idresponsavel = %s
                """, [nome, cpf, idresponsavel])
    conexao.commit()
    conexao.close()
    return redirect("/responsavel")

@app.route("/aluno", methods=["GET", "POST"])
def aluno():
    if request.method == "GET":
        conexao, cursor = conectar()
        cursor.execute("""
                            SELECT idresponsavel, nome, cpf FROM responsavel
                        
                    """)
        responsaveis = cursor.fetchall()
        conexao.close()
        return render_template("aluno.html", responsaveis = responsaveis)

    if request.method == "POST":
        nome = request.form.get("nome")
        idresponsavel = request.form.get("idresponsavel")

        conexao, cursor = conectar()
        cursor.execute("""
                        INSERT INTO aluno (nome, idresponsavel)
                        VALUES (%s, %s);
                    """, [nome, idresponsavel])
        conexao.commit()
        conexao.close()
        return redirect("/aluno")

app.run(debug=True)