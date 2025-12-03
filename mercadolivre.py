from datetime import datetime
import os
from neo4j import GraphDatabase
import Functions
import json

uri = "neo4j+s://a9d63437.databases.neo4j.io"
user = "neo4j"
password = "5F2XfZUcc4AzIF3JvYNvh1r4vZFgUiSo_gOpCvDxjSI"

driver = GraphDatabase.driver(uri, auth=(user, password))

usuario_colection = Functions.Usuario(driver)
produto_colection = Functions.Produto(driver)
compras_colection = Functions.Compra(driver)
lista_colection = Functions.Lista(driver)

# Funções de CREATE
def create_usuario(tipo, rg_cnh, cnpj, nome, email, senha, nickName, imagem, cep, numero, complemento):
    if tipo == 'cliente':
        data = {
            "usu_tipo": tipo,
            "usu_rg_cnh": rg_cnh,
            "usu_cnpj": "",
            "usu_nome": nome,
            "usu_email": email,
            "usu_senha": senha,
            "usu_nickname": nickName,
            "usu_imagem": imagem,
            "usu_cep": cep,
            "usu_numero": numero,
            "usu_complemento": complemento,
            "telefones": "",
            "listas": "",
            "compras": ""
        }
    else:
        data = {
            "usu_tipo": tipo,
            "usu_rg_cnh": "",
            "usu_cnpj": cnpj,
            "usu_nome": nome,
            "usu_email": email,
            "usu_senha": senha,
            "usu_nickname": nickName,
            "usu_imagem": imagem,
            "usu_cep": cep,
            "usu_numero": numero,
            "usu_complemento": complemento,
            "telefones": "",
            "listas": "",
            "compras": ""
        }
    usuario_colection.insert_one(data)

def create_produto(nome, valorTot, estoque, imagens, descricao, categoria, vendedor):
    data = {
        'prod_nome': nome,
        'prod_valorTot': valorTot,
        'prod_estoque': estoque,
        'prod_imagens': imagens,
        'prod_descricao': descricao,
        'prod_categoria': categoria,
        'compras': ""
    }
    produto_node = produto_colection.insert_one(data)

    # Link Produto to Vendedor (which is a Usuario)
    vendedor_node = usuario_colection.find_one({"usu_nickname": vendedor['usu_nickname']})
    if vendedor_node:
        produto_colection.add_vendedor(produto_node, vendedor_node)

def create_compra(data, notaFiscal, produtos, usuario):
    valor = 0

    for x in produtos:
        valor += x['prod_valorTot']

    data = {
        'comp_data': data,
        'comp_status': False,
        'comp_dataChegada': None,
        'comp_valor': int(valor),
        'comp_notaFiscal': notaFiscal,
        'Produtos': json.dumps(produtos),
        'Usuario': json.dumps(usuario)
    }

    compra_node = compras_colection.insert_one(data)

    # Link Compra to Produtos
    for produto in produtos:
        produto_node = produto_colection.find_one({"id": produto['id']})
        if produto_node:
            compras_colection.add_product(compra_node, produto_node)

    # Link Compra to Usuario
    usuario_node = usuario_colection.find_one({"id": usuario['id']})
    if usuario_node:
        compras_colection.create_relationship(compra_node, usuario_node, "FEITO_POR")

def print_menu_options(tipo):
    os.system('cls')

    if tipo == 'inicial':
        print("""| MERCADO LIVRE |
1 - Menu do cliente
2 - Menu de produtos
3 - Menu de compras
0 - Sair""")
    
    elif tipo == 'cliente':
        print("| OPÇÕES DE ADMINISTRADOR |")
        print("""1 - Cadastrar um novo usuário
2 - Vizualizar todos os usuário cadastrados\n""")
        print("| OPÇÕES DE USUÁRIO |")
        print("""5 - telefones
6 - Listas
0 - Voltar""")
    
    elif tipo == 'telefone':
        print("""1 - Cadastrar um novo telefone
2 - Vizualizar todos os telefones de um usuário
0 - Voltar\n""")
        
    elif tipo == 'lista':
        print("""1 - Cadastrar uma nova lista
2 - Vizualizar todas as listas de um usuário
5 - Atrelar um produto à uma lista
0 - Voltar\n""")
    

    elif tipo == 'produto':
        print("| OPÇÕES DE ADMINISTRADOR |")
        print("""1 - Cadastrar um novo produto
2 - Vizualizar todos os produtos cadastrados
0 - Voltar""")
    
    elif tipo == 'compra':
        print("| OPÇÕES DE ADMINISTRADOR |")
        print("""1 - Cadastrar uma nova compra
2 - Vizualizar todas as compras\n
| OPÇÕES DE USUÁRIO |
3 - Notificar chegada de compra\n
0 - Voltar""")
    

# Menu
while True:
    print_menu_options('inicial')
    entrada = input('Digite uma opção: ')

    if entrada == '1':
        # Menu cliente
        while True:
            entrada = None
            print_menu_options('cliente')
            entrada = input('Digite uma opção: ')

            # Cadastrar usuário
            if entrada == '1':
                tipo = ''
                while tipo != 'cliente' and tipo != 'vendedor':
                    tipo = input('Informe o tipo do usuário (cliente ou vendedor): ')
                if tipo == 'cliente':
                    create_usuario(
                        tipo,
                        input('Informe o rg/cnh do usuário: '),
                        None,
                        input('Informe o nome completo do usuário: '),
                        input('Informe o email do usuário: '),
                        input('Crie uma senha: '),
                        input('Informe o nome de usuário (nick-name): '),
                        None,
                        input('Informe o cep do usuário: '),
                        input('Informe o número do endereço do usuário: '),
                        input('Informe o complemento do endereço do usuário: ')
                    ) 
                else:
                    create_usuario(
                        tipo,
                        None,
                        input('Informe o cnpj do usuário: '),
                        input('Informe o nome completo do usuário'),
                        input('Informe o email do usuário'),
                        input('Crie uma senha: '),
                        input('Informe o nome de usuário (nick-name): '),
                        None,
                        input('Informe o cep do usuário'),
                        input('Informe o número do endereço do usuário: '),
                        input('Informe o complemento do endereço do usuário: ')
                    ) 
                
            
            # Vizualizar usuários
            elif entrada == '2':
                os.system('cls')
                users = usuario_colection.find()
                for user in users:
                    print('')
                    if user['usu_tipo'] == 'cliente':
                        print (f"{user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -RG/CNH: {user['usu_rg_cnh']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                    else:
                        print (f"{user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -CNPJ: {user['usu_cnpj']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")

                print('')

                ent = ''
                while ent != 'n' and ent != 'N':
                    print('Procurando um usuário em específico? Digite o nome de usuário (nick-name) dele: (N para sair)')
                    ent = input('')
                    os.system('cls')
                    try:
                        user = usuario_colection.find_one({"usu_nickname": ent})
                        if user['usu_tipo'] == 'cliente':
                            print (f"{user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -RG/CNH: {user['usu_rg_cnh']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                        else:
                            print (f"{user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -CNPJ: {user['usu_cnpj']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                    except:
                        print('Usuário não encontrado')

            # Menu telefone
            elif entrada == '5':
                while True:
                    entrada = None
                    print_menu_options('telefone')
                    entrada = input('Digite uma opção: ')

                    # Cadastrar telefone
                    if entrada == '1':
                        DDD = input('Informe o DDD do telefone: ')
                        numero = input('Informe do número do telefone: ')

                        os.system('cls')
                        users = list(usuario_colection.find())
                        usuarios = []
                        id = 0
                        for user in users:
                            print('')

                            usuarios.append(user)
                            if user['usu_tipo'] == 'cliente':
                                print (f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -RG/CNH: {user['usu_rg_cnh']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                            else:
                                print (f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -CNPJ: {user['usu_cnpj']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                            id += 1

                        print('')

                        ent = ''
                        while True:
                            try:
                                ent = input('Digite o ID do usuário que você deseja atrelar esse número de telefone: ')
                                ent = int(ent)
                                if usuarios[ent]['telefones']:
                                    usuarios[ent]['telefones'] = json.loads(usuarios[ent]['telefones'])
                                    usuarios[ent]['telefones'].append({'ddd': DDD, 'numero': numero})
                                else:
                                    usuarios[ent]['telefones'] = [{'ddd': DDD, 'numero': numero}]
                                updated_data = {
                                    'telefones': json.dumps(usuarios[ent]['telefones'])
                                }
                                print(updated_data)
                                usuario_colection.update_one(usuarios[ent]['id'], updated_data)
                                break
                            except KeyboardInterrupt:
                                break
                            except:
                                print('ID inválido!')

                    # Vizualizar telefone
                    elif entrada == '2':
                        os.system('cls')
                        users = usuario_colection.find()
                        for user in users:
                            print (f"{user['usu_nickname']} - telefones:")
                            if user['telefones']:
                                telefones = json.loads(user['telefones'])
                                for x in telefones:
                                    print(f"- {x['ddd']} {x['numero']}")
                                print('')

                        print('')

                        ent = ''
                        while ent != 'n' and ent != 'N':
                            print('Procurando um usuário em específico? Digite o nome de usuário (nick-name) dele: (N para sair)')
                            ent = input('')
                            os.system('cls')
                            try:
                                user = usuario_colection.find_one({"usu_nickname": ent})
                                print (f"{user['usu_nickname']} - telefones:")
                                for x in user['telefones']:
                                    print(f"- {x['ddd']} {x['numero']}")
                            except:
                                print('Usuário não encontrado')

                    elif entrada == '0':
                        break

            # Menu lista
            elif entrada == '6':
                while True:
                    entrada = None
                    print_menu_options('lista')
                    entrada = input('Digite uma opção: ')

                    # Cadastrar lista
                    if entrada == '1':
                        nome = input('Informe o nome da lista: ')

                        # Create the Lista node
                        lista_data = {
                            'list_nome': nome
                        }
                        lista_node = lista_colection.insert_one(lista_data)  # Use the Lista class to create a node

                        os.system('cls')
                        users = usuario_colection.find()
                        usuarios = []
                        id = 0
                        for user in users:
                            print('')

                            usuarios.append(user)
                            if user['usu_tipo'] == 'cliente':
                                print (f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -RG/CNH: {user['usu_rg_cnh']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                            else:
                                print (f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -CNPJ: {user['usu_cnpj']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                            id += 1

                        print('')

                        ent = ''
                        while True:
                            try:
                                ent = input('Digite o ID do usuário que você deseja atrelar esta lista: ')
                                ent = int(ent)

                                # Fetch the Usuario node by ID using find_one
                                usuario_node = usuario_colection.find_one({"usu_nickname": usuarios[ent]['usu_nickname']})


                                if usuario_node:
                                    # Create the relationship between Usuario and Lista
                                    usuario_colection.create_relationship(usuario_node, lista_node, "HAS_LIST")  # Link the Usuario and Lista nodes
                
                                    print(f"Lista {nome} foi criada e associada a {usuario_node['usu_nickname']}.")
                                else:
                                    print("Usuario não encontrado.")

                                break
                            except KeyboardInterrupt:
                                break
                            except:
                                print('ID inválido!')


                    # Vizualizar Lista
                    elif entrada == '2':
                        os.system('cls')
                        users = usuario_colection.find()
    
                        for user in users:
                            print(f"{user['usu_nickname']} - listas:")
        
                            # Query for the Lists related to this User
                            query = f"""
                            MATCH (u:Usuario {{id: $id}})-[:HAS_LIST]->(l:Lista)
                            RETURN l
                            """
                            with driver.session() as session:
                                result = session.run(query, id=user['id'])
                                listas = [record["l"] for record in result]
        
                            if listas:
                                for lista in listas:
                                    print(f"{lista['list_nome']}:")
                                    print(f' Produtos: ')
                
                                    # Query for the Produtos related to the Lista
                                    query_produtos = f"""
                                    MATCH (l:Lista {{id: $lista_id}})-[:CONTAINS_PRODUCT]->(p:Produto)
                                    RETURN p
                                    """
                                    with driver.session() as session:
                                        result = session.run(query_produtos, lista_id=lista['id'])
                                        produtos = [record["p"] for record in result]

                                    # Display the Produtos
                                    for produto in produtos:
                                        print(f"  -Nome: {produto['prod_nome']} -Valor: {produto['prod_valorTot']}")
        
                            else:
                                print("  Nenhuma lista encontrada.")

                            print('')

                        print('')

                        ent = ''
                        while ent != 'n' and ent != 'N':
                            print('Procurando um usuário em específico? Digite o nome de usuário (nick-name) dele: (N para sair)')
                            ent = input('')
                            os.system('cls')
        
                            try:
                                # Find the user by nickname
                                user = usuario_colection.find_one({"usu_nickname": ent})
            
                                print(f"{user['usu_nickname']} - listas:")
            
                                # Query for the Lists related to this User
                                query = f"""
                                MATCH (u:Usuario {{id: $id}})-[:HAS_LIST]->(l:Lista)
                                RETURN l
                                """
                                with driver.session() as session:
                                    result = session.run(query, id=user['id'])
                                    listas = [record["l"] for record in result]
            
                                if listas:
                                    for lista in listas:
                                        print(f"{lista['list_nome']}:")
                                        print(f' Produtos: ')

                                        # Query for the Produtos related to the Lista
                                        query_produtos = f"""
                                        MATCH (l:Lista {{id: $lista_id}})-[:CONTAINS_PRODUCT]->(p:Produto)
                                        RETURN p
                                        """
                                        with driver.session() as session:
                                            result = session.run(query_produtos, lista_id=lista['id'])
                                            produtos = [record["p"] for record in result]

                                        # Display the Produtos
                                        for produto in produtos:
                                            print(f"  -Nome: {produto['prod_nome']} -Valor: {produto['prod_valorTot']}")
                                else:
                                    print("  Nenhuma lista encontrada.")
            
                            except Exception as e:
                                print(f'Erro: {e}')
                                print('Usuário não encontrado')

                    # Atrelar um produto à uma lista
                    elif entrada == '5':
                        os.system('cls')
                        users = usuario_colection.find()
                        usuarios = []
                        id = 0
                        for user in users:
                            print('')
                            listas = []
                            # Query for the Lists related to this User
                            query = f"""
                            MATCH (u:Usuario {{id: $id}})-[:HAS_LIST]->(l:Lista)
                            RETURN l
                            """
                            with driver.session() as session:
                                result = session.run(query, id=user['id'])
                                listas = [record["l"] for record in result]

                            if len(listas) != 0:
                                usuarios.append(user)
                                print(f'ID: {id}')
                                print(f"{user['usu_nickname']} - listas:")
                                for x in listas:
                                    print(f"{x['list_nome']}:")
                                id += 1
                            print('')

                        if len(usuarios) == 0:
                            break
                        
                        print('')

                        usuario_selecionado = None
                        ent = ''
                        while True:
                            try:
                                ent = input('Digite o ID do usuário que possui a lista que você deseja adicionar produtos: ')
                                ent = int(ent)
                                usuario_selecionado = usuarios[ent]
                                break
                            except KeyboardInterrupt:
                                break
                            except:
                                print('ID inválido!')

                        id = 0
                        for x in listas:
                            print(f'ID: {id}')
                            print(f"{x['list_nome']}:")
                            id += 1

                        ent_lista = ''
                        lista_selecionada = None
                        while True:
                            try:
                                ent_lista = input('Selecione o ID da lista que você deseja adicionar produtos: ')
                                ent_lista = int(ent_lista)

                                # Use the ID of the selected list to find it in the database
                                lista_selecionada = lista_colection.find_one({"id": listas[ent_lista]['id']})  # This now returns the actual Node object
                                break
                            except KeyboardInterrupt:
                                break
                            except:
                                print('ID inválido!')

                        # Receber produtos
                        products = produto_colection.find()
                        produtos = []
                        id = 0
                        for product in products:
                            print('')
                            produtos.append(product)
                            print(f"ID: {id} - {product['prod_nome']}:\n -Preço: R$ {product['prod_valorTot']}\n -Estoque: {product['prod_estoque']}\n -descricao: {product['prod_descricao']}\n -Categoria: {product['prod_categoria']}\n")
                            id += 1

                        print('')

                        produtos_selecionados = []
                        ent = ''
                        while ent != 'N' and ent != 'n':
                            try:
                                ent = input('Digite o ID do produto a ser comprado (N para sair): ')
                                ent = int(ent)
                                produto_node = produto_colection.find_one({"id": produtos[ent]["id"]})

                                # Create the relationship between Lista and Produto
                                produto_colection.create_relationship(lista_selecionada, produto_node, "CONTAINS_PRODUCT")  # This will work now as both are Node objects

                                print(f"Produto {produto_node['prod_nome']} foi adicionado à lista {lista_selecionada['list_nome']}.")
                                break
                            except KeyboardInterrupt:
                                break
                            # except:
                            #     print('ID inválido')

                        print(f"Lista {lista_selecionada['list_nome']} foi atualizada com os produtos relacionados.")


                    elif entrada == '0':
                        break

            elif entrada == '0':
                break


    elif entrada == '2':
        # Menu produto
        while True:
            entrada = None
            print_menu_options('produto')
            entrada = input('Digite uma opção: ')

            # Cadastrar produto
            if entrada == '1':
                informacoes = []
                informacoes.append(input('Informe o nome do produto: '))
                while True:
                    try:
                        valorTot = float(input('Informe o valor do produto: '))
                        break
                    except:
                        print('Valor inválido')
                informacoes.append(valorTot)
                while True:
                    try:
                        estoque = int(input('Informe a quantidade de produto em estoque: '))
                        break
                    except:
                        print('Valor inválido')
                informacoes.append(estoque)
                informacoes.append(None)
                informacoes.append(input('Informe uma descrição para o produto: '))
                informacoes.append(input('Informe uma categoria para o produto: '))

                os.system('cls')

                # List all users that are not "cliente" (vendedores)
                users = usuario_colection.find()
                usuarios = []
                id = 0
                for user in users:
                    if user['usu_tipo'] != 'cliente':
                        usuarios.append(user)
                        print(f"ID: {id} - {user['usu_nickname']}:\n - Tipo: {user['usu_tipo']}\n - Nome: {user['usu_nome']}\n - CNPJ: {user['usu_cnpj']}\n - Email: {user['usu_email']}\n - CEP: {user['usu_cep']}\n - Número: {user['usu_numero']}\n - Complemento: {user['usu_complemento']}")
                        id += 1

                print('')

                ent = ''
                vendedor = None
                while True:
                    try:
                        ent = input('Digite o ID do vendedor atrelado a este produto: ')
                        ent = int(ent)
                        vendedor = usuarios[ent]
                        break
                    except KeyboardInterrupt:
                        break
                    except:
                        print('ID inválido!')

                # Find the vendedor node using find_one
                vendedor_node = usuario_colection.find_one({"usu_nickname": vendedor['usu_nickname']})

                if vendedor_node:
                    # Create the Produto node
                    produto_data = {
                        'prod_nome': informacoes[0],
                        'prod_valorTot': informacoes[1],
                        'prod_estoque': informacoes[2],
                        'prod_imagens': informacoes[3],  # You can set this to some value if necessary
                        'prod_descricao': informacoes[4],
                        'prod_categoria': informacoes[5]
                    }
                    produto_node = produto_colection.insert_one(produto_data)

                    # Create the relationship between Produto and Vendedor
                    produto_colection.add_vendedor(produto_node, vendedor_node)

                    print(f"Produto {produto_node['prod_nome']} foi criado e associado ao vendedor {vendedor_node['usu_nickname']}.")
                else:
                    print("Vendedor não encontrado!")

            # Vizualizar produto:
            elif entrada == '2':
                os.system('cls')
                products = produto_colection.find()
                for product in products:
                    print('')
                    print (f"{product['prod_nome']}:\n -Preço: R$ {product['prod_valorTot']}\n -Estoque: {product['prod_estoque']}\n -descricao: {product['prod_descricao']}\n -Categoria: {product['prod_categoria']}\n")

                print('')

                ent = ''
                while ent != 'n' and ent != 'N':
                    print('Procurando um produto em específico? Digite o nome dele: (N para sair)')
                    ent = input('')
                    os.system('cls')
                    try:
                        products = produto_colection.find({"prod_nome": {'$regex': ent, '$options': 'i'}})
                        for product in products:
                            print (f"{product['prod_nome']}:\n -Preço: R$ {product['prod_valorTot']}\n -Estoque: {product['prod_estoque']}\n -descricao: {product['prod_descricao']}\n -Categoria: {product['prod_categoria']}\n")
                    except:
                        print('Produto não encontrado')

            # Vizualizar vendedor de um produto
            elif entrada == '5':
                os.system('cls')
                products = produto_colection.find()
                for product in products:
                    x = product['Vendedor']
                    print('')
                    print (f"{product['prod_nome']}:\n - descricao: {product['prod_descricao']}\n - Categoria: {product['prod_categoria']}")
                    print(f'Vendedor:')
                    print(f" - Nome: {x['usu_nome']}\n - Nick-name: {x['usu_nickname']}\n - Email: {x['usu_email']}")

                print('')

                ent = ''
                while ent != 'n' and ent != 'N':
                    print('Procurando um produto em específico? Digite o nome dele: (N para sair)')
                    ent = input('')
                    os.system('cls')
                    try:
                        products = produto_colection.find({"prod_nome": {'$regex': ent, '$options': 'i'}})
                        for product in products:
                            x = product['Vendedor']
                            print('')
                            print (f"{product['prod_nome']}:\n - descricao: {product['prod_descricao']}\n - Categoria: {product['prod_categoria']}")
                            print(f'Vendedor:')
                            print(f" - Nome: {x['usu_nome']}\n- Nick-name: {x['usu_nickname']}\n- Email: {x['usu_email']}")
                    except:
                        print('Produto não encontrado')

            elif entrada == '0':
                break


    elif entrada == '3':
        while True:
            # Menu compras
            entrada = None
            print_menu_options('compra')
            entrada = input('Digite uma opção: ')


            # Cadastrar compra
            if entrada == '1':

                # Receber produtos
                products = produto_colection.find()
                produtos = []
                id = 0
                for product in products:
                    print('')
                    produtos.append(product)
                    print (f"ID: {id} - {product['prod_nome']}:\n -Preço: R$ {product['prod_valorTot']}\n -Estoque: {product['prod_estoque']}\n -descricao: {product['prod_descricao']}\n -Categoria: {product['prod_categoria']}\n")
                    id += 1

                print('') 


                produtos_selecionados = []
                ent = ''
                while ent != 'N' and  ent != 'n':
                    try:
                        ent = input('Digite o ID do produto a ser comprado (N para sair): ')
                        ent = int(ent)
                        produtos_selecionados.append({'id' : str(produtos[ent]['id']), 'prod_nome': produtos[ent]['prod_nome'], 'prod_valorTot': int(produtos[ent]['prod_valorTot'])})
                    except KeyboardInterrupt:
                        break
                    except:
                        print('ID inválido')


                #Receber cliente
                os.system('cls')
                users = usuario_colection.find()
                usuarios = []
                id = 0
                for user in users:
                    print('')
                    usuarios.append(user)
                    if user['usu_tipo'] == 'cliente':
                        print(f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -RG/CNH: {user['usu_rg_cnh']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                    else:
                        print(f"ID: {id} - {user['usu_nickname']}:\n -Tipo: {user['usu_tipo']}\n -Nome: {user['usu_nome']}\n -CNPJ: {user['usu_cnpj']}\n -Email: {user['usu_email']}\n -CEP: {user['usu_cep']}\n -Número: {user['usu_numero']}\n -Complemento: {user['usu_complemento']}")
                    id += 1

                print('')

                ent = ''
                usuario_selecionado = None
                while True:
                    try:
                        ent = input('Digite o ID do usuário que está realizando a compra: ')
                        if ent == 'N' or ent == 'n':
                            break
                        ent = int(ent)
                        usuario_selecionado = {'id': str(usuarios[ent]['id']), 'usu_nickname': usuarios[ent]['usu_nickname'], 'usu_email': usuarios[ent]['usu_email']}
                        break
                    except KeyboardInterrupt:
                        break
                    except:
                        print('ID inválido!')

                # Now, we are passing the correct filter for 'id' to find the Usuario node
                usuario_node = usuario_colection.find_one({"id": usuario_selecionado['id']})


                now = datetime.now()

                # dd/mm/YY H:M:S
                dt_string = now.strftime("%d-%m-%Y %H:%M:%S")

                create_compra(
                    dt_string,
                    input('Informe a url da nota fiscal: '),
                    produtos_selecionados,
                    usuario_selecionado,
                )


            # Vizualizar compras
            elif entrada == '2':
                os.system('cls')
                buys = compras_colection.find()
                for buy in buys:
                    print(f"ID da compra: {buy['id']}\n -Data: {buy['comp_data']}\n -Entregue? {buy['comp_status']}\n Compra chegada: {buy['comp_dataChegada']}\n -Valor: {buy['comp_valor']}")
                    print('Produtos: ')
                    buy['produtos'] = json.loads(buy['produtos'])
                    for x in buy['produtos']:
                        print(f" - {x['prod_nome']} - {x['prod_valortot']}")
                    buy['usuario'] = json.loads(buy['usuario'])
                    print(f"Usuário: \n nickName: {buy['usuario']['usu_nickname']} \n Email: {buy['usuario']['usu_email']}")
                    print('')
                input('')

            # Notificar chegada de compra
            elif entrada == '3':
                os.system('cls')
                buys = compras_colection.find()
                compras = []
                id = 0
                for buy in buys:
                    compras.append(buy)
                    print(f"ID da compra: {id}\n -Data: {buy['comp_data']}\n -Entregue? {buy['comp_status']}\n Compra chegada: {buy['comp_datachegada']}\n -Valor: {buy['comp_valor']}")
                    print('Produtos: ')
                    buy['produtos'] = json.loads(buy['produtos'])
                    for x in buy['produtos']:
                        print(f" - {x['prod_nome']} - {x['prod_valorTot']}")
                    buy['usuario'] = json.loads(buy['usuario'])
                    print(f"Usuário: \n nickName: {buy['usuario']['usu_nickname']} \n Email: {buy['usuario']['usu_email']}")
                    print('')
                    id += 1

                ent = ''
                while True:
                    try:
                        ent = input('Digite o ID da compra entregue: ')
                        ent = int(ent)
                        now = datetime.now()

                        # dd/mm/YY H:M:S
                        dt_string = now.strftime("%d-%m-%Y %H:%M:%S")

                        compras_colection.update_one(compras[ent]['id'], {'comp_status': True, 'comp_dataChegada': dt_string})
                        break

                    except KeyboardInterrupt:
                        break
                    except:
                        print('ID inválido')


            elif entrada == '0':
                break

    # Encerrar sistema
    elif entrada == '0':
        break

    driver.close()

print('Até logo :)')
